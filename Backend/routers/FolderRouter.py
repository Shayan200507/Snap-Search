from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse

from Dependencies import get_folder_service, get_image_service
from records import SearchQuery
from Services.folder_service import FolderService
from Services.image_service import ImageService

SQLRouter = APIRouter(prefix="/Folder")


@SQLRouter.post("/select")
def selectFolder(folder_service: FolderService = Depends(get_folder_service)):
    folder_id = folder_service.handle_folder_selection()
    if folder_id is None:
        return {"cancelled": True}
    return {"folder_id": folder_id}


@SQLRouter.post("/search")
def search_images(
    request: SearchQuery,
    image_service: ImageService = Depends(get_image_service),
) -> list[str]:
    return image_service.search_images(request.query, request.folder_id)


@SQLRouter.get("/{folder_id}/images")
def list_images(
    folder_id: UUID,
    image_service: ImageService = Depends(get_image_service),
) -> list[dict[str, str]]:
    return image_service.list_images(str(folder_id))


@SQLRouter.get("/{folder_id}/images/{image_id}")
def read_image(
    folder_id: UUID,
    image_id: UUID,
    folder_service: FolderService = Depends(get_folder_service),
):
    path = folder_service.get_image_path(str(folder_id), str(image_id))
    if path is None:
        raise HTTPException(404, "Image unavailable")
    return FileResponse(path, headers={"Cache-Control": "private, no-cache"})
