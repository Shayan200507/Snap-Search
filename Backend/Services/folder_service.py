import uuid
from pathlib import Path
from tkinter import Tk, filedialog

from records import FolderRecord
from Repositories.folder_repository import FolderRepository
from Services.image_service import ImageService


def select_folder() -> str:
    root = Tk()
    root.withdraw()

    try:
        folder_path = filedialog.askdirectory(
            title="Select a folder to search",
            mustexist=True
        )

        return folder_path

    finally:
        root.destroy()


class FolderService:
    def __init__(self, repository: FolderRepository, image_service: ImageService):
        self.repository = repository
        self.image_service = image_service

    def get_image_path(self, folder_id: str, image_id: str) -> Path | None:
        directory = self.repository.get_folder_path(folder_id)
        if directory is None:
            return None
        return self.image_service.resolve_image_path(folder_id, image_id, directory)

    def handle_folder_selection(self) -> str | None:
        directory = select_folder()
        if not directory:
            return None

        directory = str(Path(directory).resolve())
        folder = self.repository.find_by_path(directory)
        if folder is not None:
            self.image_service.partial_index_folder(directory, folder.id)
            self.repository.update_last_scanned(folder.id)
        else:
            folder = FolderRecord(id=str(uuid.uuid4()), folder_path=directory)
            self.repository.add_path(folder)
            self.image_service.index_folder(directory, folder.id)

        return folder.id


if __name__ == "__main__":
    path = select_folder()
    print(path)


