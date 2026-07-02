from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document

from app.exceptions.rag_exceptions import LoaderException
from app.utils.logger import get_logger

logger = get_logger(__name__)


class PDFLoader:
    """Loader for loading and parsing PDF documents."""

    def load(self, file_path: str) -> list[Document]:
        """Load and parse the PDF file into a list of Document objects.

        Args:
            file_path: The absolute or relative path to the PDF file.

        Returns:
            A list of loaded Document objects.

        Raises:
            LoaderException: If the file path is empty or does not exist.
        """
        if not file_path:
            raise LoaderException("File path cannot be empty.")

        path = Path(file_path)
        if not path.exists():
            raise LoaderException(f"File not found: {file_path}")

        try:
            logger.info("Loading PDF document from: %s", file_path)
            loader = PyPDFLoader(str(path))
            return loader.load()
        except Exception as e:
            logger.error("Failed to load PDF document %s: %s", file_path, e)
            raise LoaderException(f"Failed to load PDF document {file_path}: {e}") from e