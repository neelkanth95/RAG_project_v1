from langchain_core.documents import Document

from app.config.settings import COLLECTION_NAME, TOP_K
from app.embeddings.embedding_model import EmbeddingModel
from app.exceptions.rag_exceptions import RetrievalException
from app.utils.logger import get_logger
from app.vectorstore.chroma_store import ChromaVectorStore

logger = get_logger(__name__)


class Retriever:
    """Retrieves the most relevant documents from the vector database."""

    def __init__(self, collection_name: str = COLLECTION_NAME) -> None:
        """Initialize the Retriever.

        Args:
            collection_name: The name of the vector database collection.
        """
        self.embedder = EmbeddingModel()
        self.vector_store = ChromaVectorStore(collection_name)

    def retrieve(
        self,
        query: str,
        k: int = TOP_K,
    ) -> list[Document]:
        """Retrieve the top-k most relevant documents for a user query.

        Args:
            query: The search query string.
            k: The number of relevant documents to retrieve.

        Returns:
            A list of relevant Document objects.

        Raises:
            RetrievalException: If retrieval fails.
        """
        if not query:
            logger.warning("Empty query query passed to retrieve. Returning empty list.")
            return []

        try:
            logger.info("Executing retrieval query: '%s' (k=%d)", query, k)

            # Convert query into embedding
            query_embedding = self.embedder.embed_query(query)

            # Search vector database
            results = self.vector_store.search(
                query_embedding=query_embedding,
                n_results=k
            )

            # No matching documents
            if not results.get("documents") or not results["documents"][0]:
                logger.info("No matching documents found in vector store.")
                return []

            # Convert Chroma response into LangChain Documents
            documents = [
                Document(
                    page_content=text,
                    metadata=metadata
                )
                for text, metadata in zip(
                    results["documents"][0],
                    results["metadatas"][0]
                )
            ]

            logger.info("Retrieved %d relevant documents.", len(documents))
            return documents
        except Exception as e:
            logger.error("Failed to execute retrieval for query: %s", e)
            raise RetrievalException(f"Failed to execute retrieval: {e}") from e