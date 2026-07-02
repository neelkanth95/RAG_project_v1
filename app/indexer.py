from pathlib import Path

from app.config.settings import COLLECTION_NAME
from app.embeddings.embedding_model import EmbeddingModel
from app.exceptions.rag_exceptions import (
    EmbeddingException,
    LoaderException,
    RAGException,
    VectorStoreException,
)
from app.ingestion.ingest import Ingestor
from app.utils.logger import get_logger
from app.vectorstore.chroma_store import ChromaVectorStore

logger = get_logger(__name__)


class Indexer:
    """Orchestrator for parsing document directories and indexing them into the vector database."""

    def __init__(self, collection_name: str = COLLECTION_NAME) -> None:
        """Initialize the Indexer.

        Args:
            collection_name: The target vector collection name.
        """
        self.ingestor = Ingestor()
        self.embedder = EmbeddingModel()
        self.vector_store = ChromaVectorStore(collection_name)
        logger.info("Indexer initialized with collection: %s", collection_name)

    def index_pdf(self, file_path: str) -> None:
        """Parse a single PDF file, compute embeddings, and insert them into the vector store.

        Args:
            file_path: The file path of the PDF document.

        Raises:
            RAGException: If ingestion, embedding, or database storage fail.
        """
        logger.info("Indexing PDF document: %s", file_path)
        try:
            documents = self.ingestor.ingest(file_path)
            if not documents:
                logger.warning("No chunks generated from: %s. Skipping embedding.", file_path)
                return

            embeddings = self.embedder.embed_documents(documents)

            self.vector_store.add_documents(
                documents=documents,
                embeddings=embeddings,
            )
            logger.info("Successfully indexed %d chunks from %s", len(documents), file_path)
        except (LoaderException, EmbeddingException, VectorStoreException) as e:
            logger.error("Failed to index PDF %s due to component error: %s", file_path, e)
            raise
        except Exception as e:
            logger.error("Unexpected failure during indexing of %s: %s", file_path, e)
            raise RAGException(f"Failed to index PDF {file_path}: {e}") from e

    def index_directory(self, directory: str) -> None:
        """Recursively scan a directory for PDFs and index them.

        Args:
            directory: Directory path containing target PDF files.

        Raises:
            RAGException: If directory is invalid.
        """
        path = Path(directory)
        if not path.exists() or not path.is_dir():
            raise RAGException(f"Directory invalid or not found: {directory}")

        logger.info("Scanning directory for PDF documents: %s", directory)
        pdf_files = list(path.rglob("*.pdf"))
        logger.info("Found %d PDF file(s) to index.", len(pdf_files))

        for pdf in pdf_files:
            try:
                self.index_pdf(str(pdf))
            except Exception as e:
                logger.warning("Skipping file %s due to indexing failure: %s", pdf, e)