import time

from records import FolderRecord


class FolderRepository:
    def __init__(self, folders_table):
        self.folders_table = folders_table

    def get_folder_path(self, folder_id: str) -> str | None:
        escaped_id = folder_id.replace("'", "''")
        rows = (
            self.folders_table.search()
            .where(f"id = '{escaped_id}'")
            .select(["folder_path"])
            .limit(1)
            .to_list()
        )
        return rows[0]["folder_path"] if rows else None

    def find_by_path(self, directory: str) -> FolderRecord | None:
        escaped_directory = directory.replace("'", "''")
        results = (
            self.folders_table.search()
            .where(f"folder_path = '{escaped_directory}'")
            .limit(1)
            .to_list()
        )
        return FolderRecord.model_validate(results[0]) if results else None



    def add_path(self, record: FolderRecord) -> FolderRecord:
        self.folders_table.add([record])
        return record

    def update_last_scanned(self, folder_id: str) -> None:
        escaped_id = folder_id.replace("'", "''")
        self.folders_table.update(
            where=f"id = '{escaped_id}'",
            values={"last_scanned": time.time()},
        )





