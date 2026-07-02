from datetime import datetime, timezone
import uuid

from langchain_core.documents import Document


class MetadataManager:
    """Manager for assigning metadata to Document text chunks."""

    def __init__(self, file_type: str = "pdf") -> None:
        """Initialize the MetadataManager.

        Args:
            file_type: The format of the file (e.g. 'pdf').
        """
        self.file_type = file_type

    def add_metadata(self, chunks: list[Document]) -> list[Document]:
        """Generate and append metadata dict values to a list of chunks.

        Args:
            chunks: A list of Document chunks.

        Returns:
            The list of Document chunks with updated metadata.
        """
        document_id = str(uuid.uuid4())
        created_at = datetime.now(timezone.utc).isoformat()

        for index, chunk in enumerate(chunks, start=1):
            chunk.metadata.update({
                "chunk_id": index,
                "file_type": self.file_type,
                "document_id": document_id,
                "created_at": created_at,
            })

        return chunks