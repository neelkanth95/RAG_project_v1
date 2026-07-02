from langchain_core.documents import Document

from app.config.settings import CHUNK_OVERLAP, CHUNK_SIZE
from app.exceptions.rag_exceptions import LoaderException
from app.ingestion.chunker import DocumentChunker
from app.ingestion.metadata import MetadataManager
from app.ingestion.pdf_loader import PDFLoader
from app.utils.logger import get_logger

logger = get_logger(__name__)


class Ingestor:
    """Orchestrates document loading, chunking, and metadata enhancement."""

    def __init__(
        self,
        chunk_size: int = CHUNK_SIZE,
        chunk_overlap: int = CHUNK_OVERLAP,
        file_type: str = "pdf",
    ) -> None:
        """Initialize the Ingestor.

        Args:
            chunk_size: Target size of each chunk.
            chunk_overlap: Target overlap size of chunks.
            file_type: Format of the files being loaded.
        """
        self.loader = PDFLoader()
        self.chunker = DocumentChunker(chunk_size, chunk_overlap)
        self.metadata_manager = MetadataManager(file_type)

    def ingest(self, file_path: str) -> list[Document]:
        """Ingest a document, loading, chunking, and attaching metadata.

        Args:
            file_path: Location of the file to ingest.

        Returns:
            A list of chunked Document objects.

        Raises:
            LoaderException: If any ingestion step fails.
        """
        logger.info("Starting ingestion workflow for file: %s", file_path)
        try:
            documents = self.loader.load(file_path)
            if not documents:
                logger.warning("No documents were loaded from: %s", file_path)
                return []

            chunks = self.chunker.split_documents(documents)
            chunks = self.metadata_manager.add_metadata(chunks)
            logger.info("Successfully ingested %s into %d chunks", file_path, len(chunks))
            return chunks
        except LoaderException as e:
            # Re-raise LoaderException directly
            raise e
        except Exception as e:
            logger.error("Ingestion failed for file %s: %s", file_path, e)
            raise LoaderException(f"Failed to ingest document {file_path}: {e}") from e