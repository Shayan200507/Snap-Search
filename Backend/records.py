from lancedb.pydantic import LanceModel, Vector
from pydantic import BaseModel, Field


class SearchQuery(BaseModel):
    query: str = Field(pattern=r"\S")
    folder_id: str = Field(pattern=r"\S")


class ImageRecord(LanceModel):
    id: str
    folder_id: str
    file_path: str
    vector: Vector(512, nullable=False)  # pyright: ignore[reportInvalidTypeForm]
    last_modified: float
    file_size: int
    ocr_text: str = ""


class FolderRecord(LanceModel):
    id: str
    folder_path: str
    last_scanned: float | None = None
