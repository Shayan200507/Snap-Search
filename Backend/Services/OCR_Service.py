import os
from pathlib import Path

import pytesseract
from PIL import Image

TESSERACT_DIR = Path(__file__).resolve().parents[1] / "resources" / "Tesseract-OCR"
pytesseract.pytesseract.tesseract_cmd = str(TESSERACT_DIR / "tesseract.exe")
os.environ["TESSDATA_PREFIX"] = str(TESSERACT_DIR / "tessdata")


class OCR_Service:

    def extract_text(self, file_path: str) -> str:
        with Image.open(file_path) as image:
            text = pytesseract.image_to_string(image.convert("RGB"))

        return " ".join(text.lower().split())
