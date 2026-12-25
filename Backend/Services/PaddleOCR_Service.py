from paddleocr import PaddleOCR
from pathlib import Path

class PaddleOCRService:
    def __init__(self, paddle_ocr: PaddleOCR):
        self.paddle_ocr = paddle_ocr

    def extract_text(self, file_path: str) -> str:
        results = self.paddle_ocr.predict(str(Path(file_path)))

        texts = []

        for result in results:
            texts.extend(result["rec_texts"])

        return " ".join(texts)    

