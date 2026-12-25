

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import torch
from transformers import AutoModel,AutoProcessor
from paddleocr import PaddleOCR

from contextlib import asynccontextmanager
import psycopg
from pgvector.psycopg import register_vector
import lancedb

from records import FolderRecord, ImageRecord
from routers.FolderRouter import SQLRouter as folder_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Starting server")

   


    db = lancedb.connect("./data/snapsearch")
    Imagestable = db.create_table(
        "images",
        schema=ImageRecord,
        exist_ok=True
    )


    Folderstable = db.create_table(
        "folders",
        schema=FolderRecord,
        exist_ok=True

    )


    if torch.cuda.is_available():
        device = "cuda"

        print("Device:", torch.cuda.get_device_name(0))
        print("VRAM:", torch.cuda.get_device_properties(0).total_memory / 1024**3, "GB")

    else:
        device = "cpu"
        print("Running on CPU") 

    model_name = "openai/clip-vit-base-patch32"

    device = "cuda" if torch.cuda.is_available() else "cpu"

    model = AutoModel.from_pretrained(model_name).to(device)
    processor = AutoProcessor.from_pretrained(model_name)
    model.eval()

    app.state.paddle_ocr = PaddleOCR(
        lang="en",
        device="cpu",
        text_detection_model_name="PP-OCRv5_mobile_det",
        text_recognition_model_name="en_PP-OCRv5_mobile_rec",
        use_doc_orientation_classify=False,
        use_doc_unwarping=False,
        use_textline_orientation=True,
        mkldnn_cache_capacity=2,
        cpu_threads=4

    )

    app.state.db = db
    app.state.images_table = Imagestable
    app.state.folders_table = Folderstable
    app.state.model = model
    app.state.processor = processor
    app.state.device = device



    yield

    print("Stopping server")


app = FastAPI(title="SQLWhisper API", version="0.1.0", lifespan=lifespan)
app.include_router(folder_router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)








@app.get("/health", tags=["health"])
def health():
    return {"status": "ok"}
