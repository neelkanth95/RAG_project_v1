import chromadb
from langchain_core.documents import Document

from app.config.settings import COLLECTION_NAME, VECTOR_DB_PATH
from app.exceptions.rag_exceptions import VectorStoreException
from app.utils.logger import get_logger

logger = get_logger(__name__)


class ChromaVectorStore:
    """Vector database manager using ChromaDB for storage and retrieval."""

    def __init__(self, collection_name: str = COLLECTION_NAME) -> None:
        """Initialize the ChromaVectorStore.

        Args:
            collection_name: The name of the ChromaDB collection.

        Raises:
            VectorStoreException: If initialization of client or collection fails.
        """
        try:
            logger.info(
                "Connecting to ChromaDB at: %s (collection: %s)",
                VECTOR_DB_PATH,
                collection_name,
            )
            self.client = chromadb.PersistentClient(path=VECTOR_DB_PATH)
            self.collection = self.client.get_or_create_collection(name=collection_name)
        except Exception as e:
            logger.error("Failed to initialize ChromaDB client: %s", e)
            raise VectorStoreException(f"Failed to initialize ChromaDB client: {e}") from e

    def add_documents(
        self,
        documents: list[Document],
        embeddings: list[list[float]],
    ) -> None:
        """Add documents and their corresponding vector embeddings to ChromaDB.

        Args:
            documents: A list of Document objects.
            embeddings: A list of embedding float vectors.

        Raises:
            VectorStoreException: If database insertion fails.
        """
        if not documents or not embeddings:
            logger.warning("Empty documents or embeddings passed to add_documents. Skipping.")
            return

        try:
            logger.info("Adding %d documents to collection", len(documents))
            ids = [
                f"{doc.metadata['document_id']}_{doc.metadata['chunk_id']}"
                for doc in documents
            ]
            texts = [doc.page_content for doc in documents]
            metadatas = [doc.metadata for doc in documents]

            self.collection.add(
                ids=ids,
                documents=texts,
                embeddings=embeddings,
                metadatas=metadatas,
            )
            logger.info("Successfully added documents to vector store.")
        except Exception as e:
            logger.error("Failed to add documents to vector store: %s", e)
            raise VectorStoreException(f"Failed to add documents to vector store: {e}") from e

    def search(self, query_embedding: list[float], n_results: int = 5) -> dict:
        """Query ChromaDB with a query vector embedding.

        Args:
            query_embedding: The vector embedding representation of the query.
            n_results: Number of nearest documents to return.

        Returns:
            A dictionary containing the query results ('ids', 'documents', 'metadatas', 'distances').

        Raises:
            VectorStoreException: If query execution fails.
        """
        try:
            logger.info("Searching vector database for nearest matches (k=%d)", n_results)
            return self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
            )
        except Exception as e:
            logger.error("Vector database search failed: %s", e)
            raise VectorStoreException(f"Vector store search failed: {e}") from e

    def delete(self, ids: list[str]) -> None:
        """Delete specific document chunks by their IDs.

        Args:
            ids: List of unique document chunk IDs.

        Raises:
            VectorStoreException: If deletion fails.
        """
        try:
            logger.info("Deleting %d entries from collection", len(ids))
            self.collection.delete(ids=ids)
        except Exception as e:
            logger.error("Failed to delete entries from vector store: %s", e)
            raise VectorStoreException(f"Failed to delete entries from vector store: {e}") from e

    def reset(self) -> None:
        """Clear and recreate the collection.

        Raises:
            VectorStoreException: If database recreation fails.
        """
        try:
            logger.info("Resetting ChromaDB collection: %s", self.collection.name)
            self.client.delete_collection(self.collection.name)
            self.collection = self.client.get_or_create_collection(name=self.collection.name)
            logger.info("Successfully reset ChromaDB collection.")
        except Exception as e:
            logger.error("Failed to reset vector store: %s", e)
            raise VectorStoreException(f"Failed to reset vector store: {e}") from e

    def count(self) -> int:
        """Return the total number of document chunks currently in the collection.

        Returns:
            The total chunk count.

        Raises:
            VectorStoreException: If the database count operation fails.
        """
        try:
            return self.collection.count()
        except Exception as e:
            logger.error("Failed to count vectors in collection: %s", e)
            raise VectorStoreException(f"Failed to count vectors in collection: {e}") from e