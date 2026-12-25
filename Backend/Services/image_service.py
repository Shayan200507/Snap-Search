import uuid
from pathlib import Path
from typing import Iterator

from records import ImageRecord
from Repositories.image_repository import ImageRepository
from Services.model_service import ModelService
from Services.OCR_Service import OCR_Service
from Services.PaddleOCR_Service import PaddleOCRService

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


class ImageService:
    def __init__(
        self,
        repository: ImageRepository,
        model_service: ModelService,
        ocr_service: OCR_Service,
        paddle_ocr_service: PaddleOCRService,
    ):
        self.repository = repository
        self.model_service = model_service
        self.ocr_service = ocr_service
        self.paddle_ocr_service = paddle_ocr_service

    def resolve_image_path(self, folder_id: str, image_id: str, directory: str) -> Path | None:
        file_path = self.repository.get_image_path(folder_id, image_id)
        if file_path is None:
            return None
        path = Path(file_path).resolve()
        if not path.is_relative_to(Path(directory).resolve()):
            return None
        if not path.is_file() or path.suffix.lower() not in IMAGE_EXTENSIONS:
            return None
        return path

    def list_images(self, folder_id: str) -> list[dict[str, str]]:
        images = self.repository.list_images(folder_id)
        return sorted(images, key=lambda image: image["file_path"].casefold())

    def search_images(self, query: str, folder_id: str) -> list[str]:
        text_matches = self.repository.search_images_ocr(query, folder_id)
        embedding = self.model_service.generate_text_embedding(query)
        visual_matches = self.repository.search_images(embedding.squeeze(0).tolist(), folder_id)
        return list(dict.fromkeys(text_matches + visual_matches))[:10]

    def scan_images(self, directory: str) -> Iterator[Path]:
        for path in Path(directory).rglob("*"):
            if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS:
                yield path

    def create_image_record(self, path: str, folder_id: str) -> ImageRecord:
        metadata = Path(path).stat()
        embedding = self.model_service.generate_embedding(path)
        assert embedding is not None

        return ImageRecord(
            id=str(uuid.uuid4()),
            folder_id=folder_id,
            file_path=path,
            file_size=metadata.st_size,
            last_modified=metadata.st_mtime,
            vector=embedding.squeeze(0).tolist(),
            ocr_text=" ".join(self.paddle_ocr_service.extract_text(path).lower().split()),
        )

    def index_folder(self, directory: str, folder_id: str):
        for path in self.scan_images(directory):
            record = self.create_image_record(str(path), folder_id)
            self.repository.add_image(record)


    def partial_index_folder(self, directory: str, folder_id: str):
        scanned_paths = set()
        for path in self.scan_images(directory):
            file_path = str(path)
            scanned_paths.add(file_path)
            if not self.repository.exists(file_path):
                self.repository.add_image(self.create_image_record(file_path, folder_id))
            elif self.repository.is_modified(file_path):
                self.repository.update_image(self.create_image_record(file_path, folder_id))

        indexed_paths = self.repository.get_image_paths(folder_id)
        missing_paths = []
        for file_path in indexed_paths - scanned_paths:
            # A scan can skip files that are still on disk.
            try:
                Path(file_path).stat()
            except FileNotFoundError:
                missing_paths.append(file_path)

        if missing_paths and Path(directory).is_dir():
            self.repository.delete_image_paths(folder_id, missing_paths)








    


