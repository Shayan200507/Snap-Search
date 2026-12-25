
from fastapi import Depends, Request
from paddleocr import PaddleOCR

from Repositories.folder_repository import FolderRepository
from Repositories.image_repository import ImageRepository
from Services.image_service import ImageService
from Services.folder_service import FolderService
from Services.model_service import ModelService
from Services.OCR_Service import OCR_Service
from Services.PaddleOCR_Service import PaddleOCRService
from transformers import CLIPModel,CLIPProcessor


def get_folders_table(request: Request):
    return request.app.state.folders_table




def get_images_table(request: Request):
    return request.app.state.images_table

def get_model(request: Request)-> CLIPModel:
    return request.app.state.model

def get_processor(request: Request)->CLIPProcessor:
    return request.app.state.processor


def get_device(request: Request) -> str:
    return request.app.state.device


def get_folder_repository(folders_table=Depends(get_folders_table)) -> FolderRepository:
    return FolderRepository(folders_table)


def get_image_repository(images_table=Depends(get_images_table)) -> ImageRepository:
    return ImageRepository(images_table)


def get_model_service(
    model: CLIPModel = Depends(get_model),
    processor: CLIPProcessor = Depends(get_processor),
    device: str = Depends(get_device),
) -> ModelService:
    return ModelService(model, processor, device)


def get_ocr_service() -> OCR_Service:
    return OCR_Service()


def get_paddle_ocr(request: Request) -> PaddleOCR:
    return request.app.state.paddle_ocr


def get_paddle_ocr_service(
    paddle_ocr: PaddleOCR = Depends(get_paddle_ocr),
) -> PaddleOCRService:
    return PaddleOCRService(paddle_ocr)


def get_image_service(
    images_repository: ImageRepository = Depends(get_image_repository),
    model_service: ModelService = Depends(get_model_service),
    ocr_service: OCR_Service = Depends(get_ocr_service),
    paddle_ocr_service: PaddleOCRService = Depends(get_paddle_ocr_service),
) -> ImageService:
    return ImageService(images_repository, model_service, ocr_service, paddle_ocr_service)


def get_folder_service(
    repository: FolderRepository = Depends(get_folder_repository),
    image_service: ImageService = Depends(get_image_service),
) -> FolderService:
    return FolderService(repository, image_service)




