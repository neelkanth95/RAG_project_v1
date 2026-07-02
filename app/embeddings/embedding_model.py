from langchain_core.documents import Document
from sentence_transformers import SentenceTransformer

from app.config.settings import EMBEDDING_MODEL
from app.exceptions.rag_exceptions import EmbeddingException
from app.utils.logger import get_logger

logger = get_logger(__name__)


class EmbeddingModel:
    """Model wrapper for generating sentence/document text embeddings."""

    def __init__(self, model_name: str = EMBEDDING_MODEL) -> None:
        """Initialize the EmbeddingModel.

        Args:
            model_name: Name of the SentenceTransformer model to load.

        Raises:
            EmbeddingException: If loading the embedding model fails.
        """
        try:
            logger.info("Initializing SentenceTransformer model: %s", model_name)
            self.model = SentenceTransformer(model_name)
        except Exception as e:
            logger.error("Failed to initialize embedding model %s: %s", model_name, e)
            raise EmbeddingException(f"Failed to load embedding model {model_name}: {e}") from e

    def embed_documents(self, documents: list[Document]) -> list[list[float]]:
        """Generate embeddings for a list of Document objects.

        Args:
            documents: List of Document objects to embed.

        Returns:
            A list of float lists representing document embeddings.

        Raises:
            EmbeddingException: If embedding generation fails.
        """
        if not documents:
            return []

        try:
            # Extract text from each Document
            texts = [doc.page_content for doc in documents]

            logger.info("Generating embeddings for %d document chunks", len(texts))
            embeddings = self.model.encode(
                texts,
                convert_to_numpy=True
            )
            return embeddings.tolist()
        except Exception as e:
            logger.error("Failed to generate document embeddings: %s", e)
            raise EmbeddingException(f"Failed to generate document embeddings: {e}") from e

    def embed_query(self, query: str) -> list[float]:
        """Generate an embedding for a single text query string.

        Args:
            query: The user query string to embed.

        Returns:
            A list of floats representing the query embedding.

        Raises:
            EmbeddingException: If query embedding generation fails.
        """
        if not query:
            raise EmbeddingException("Query string cannot be empty.")

        try:
            logger.debug("Generating embedding for query")
            embedding = self.model.encode(
                query,
                convert_to_numpy=True
            )
            return embedding.tolist()
        except Exception as e:
            logger.error("Failed to generate query embedding: %s", e)
            raise EmbeddingException(f"Failed to generate query embedding: {e}") from e