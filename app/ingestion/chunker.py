from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config.settings import CHUNK_OVERLAP, CHUNK_SIZE


class DocumentChunker:
    """Helper class to split large Documents into smaller text chunks."""

    def __init__(
        self,
        chunk_size: int = CHUNK_SIZE,
        chunk_overlap: int = CHUNK_OVERLAP,
    ) -> None:
        """Initialize the DocumentChunker with chunking parameters.

        Args:
            chunk_size: Max size of each text chunk.
            chunk_overlap: Overlapping character count between consecutive chunks.
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
        )

    def split_documents(self, documents: list[Document]) -> list[Document]:
        """Split a list of Documents into smaller chunks.

        Args:
            documents: List of Document objects to be split.

        Returns:
            A list of chunked Document objects.
        """
        return self.text_splitter.split_documents(documents)