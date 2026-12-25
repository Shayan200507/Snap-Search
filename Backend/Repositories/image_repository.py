from pathlib import Path

from records import ImageRecord


class ImageRepository:
    def __init__(self, images_table):
        self.images_table = images_table

    def get_image_path(self, folder_id: str, image_id: str) -> str | None:
        folder = folder_id.replace("'", "''")
        image = image_id.replace("'", "''")
        rows = (
            self.images_table.search()
            .where(f"folder_id = '{folder}' AND id = '{image}'")
            .select(["file_path"])
            .limit(1)
            .to_list()
        )
        return rows[0]["file_path"] if rows else None

    def list_images(self, folder_id: str) -> list[dict[str, str]]:
        escaped_id = folder_id.replace("'", "''")
        return (
            self.images_table.search()
            .where(f"folder_id = '{escaped_id}'")
            .select(["id", "file_path"])
            .limit(None)
            .to_list()
        )

    def search_images(self, vector: list[float], folder_id: str | None = None) -> list[str]:
        search = self.images_table.search(vector)
        if folder_id is not None:
            escaped_id = folder_id.replace("'", "''")
            search = search.where(f"folder_id = '{escaped_id}'", prefilter=True)

        matches = (
            search.distance_type("cosine")
            .distance_range(upper_bound=0.78)
            .select(["file_path", "_distance"])
            .limit(10)
            .to_list()
        )
        return [match["file_path"] for match in matches]

    def search_images_ocr(self, query: str, folder_id: str) -> list[str]:
        phrase = " ".join(query.lower().split()).replace("'", "''")
        if not phrase:
            return []

        escaped_id = folder_id.replace("'", "''")
        # OCR often splits a phrase across lines.
        matches = (
            self.images_table.search()
            .where(
                    f"folder_id = '{escaped_id}' AND contains(ocr_text, '{phrase}')"
            )
            .select(["file_path"])
            .limit(10)
            .to_list()
        )
        return [match["file_path"] for match in matches]

    def add_image(self, record: ImageRecord) -> None:
        self.images_table.add([record])

    def get_image_paths(self, folder_id: str) -> set[str]:
        escaped_id = folder_id.replace("'", "''")
        rows = (
            self.images_table.search()
            .where(f"folder_id = '{escaped_id}'")
            .select(["file_path"])
            .limit(None)
            .to_list()
        )
        return {row["file_path"] for row in rows}

    def delete_image_paths(self, folder_id: str, paths: list[str]) -> None:
        escaped_id = folder_id.replace("'", "''")
        for offset in range(0, len(paths), 100):
            batch = paths[offset:offset + 100]
            values = ", ".join("'" + path.replace("'", "''") + "'" for path in batch)
            self.images_table.delete(
                f"folder_id = '{escaped_id}' AND file_path IN ({values})"
            )

    def update_image(self, record: ImageRecord) -> None:
        escaped_path = record.file_path.replace("'", "''")
        self.images_table.update(
            where=f"file_path = '{escaped_path}'",
            values=record.model_dump(include={"last_modified", "file_size", "vector", "ocr_text"}),
        )

    def _find_metadata(self, file_path: str) -> dict | None:
        escaped_path = file_path.replace("'", "''")
        matches = (
            self.images_table.search()
            .where(f"file_path = '{escaped_path}'")
            .select(["last_modified", "file_size"])
            .limit(1)
            .to_list()
        )
        return matches[0] if matches else None

    def exists(self, file_path: str) -> bool:
        return self._find_metadata(file_path) is not None

    def is_modified(self, file_path: str) -> bool:
        metadata = self._find_metadata(file_path)
        if metadata is None:
            return False

        current = Path(file_path).stat()
        return (
            metadata["last_modified"] != current.st_mtime
            or metadata["file_size"] != current.st_size
        )
