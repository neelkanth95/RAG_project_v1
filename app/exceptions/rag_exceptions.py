class RAGException(Exception):
    """Base exception class for all exceptions raised by the RAG application."""
    pass


class LoaderException(RAGException):
    """Exception raised when document loading or ingestion operations fail."""
    pass


class EmbeddingException(RAGException):
    """Exception raised when sentence embedding model or encoding operations fail."""
    pass


class VectorStoreException(RAGException):
    """Exception raised when vector database (ChromaDB) connection or write/query operations fail."""
    pass


class RetrievalException(RAGException):
    """Exception raised when context retrieval query execution fails."""
    pass


class LLMException(RAGException):
    """Exception raised when LLM client connection or text generation fails."""
    pass


class EvaluationException(RAGException):
    """Exception raised when evaluating answers or calculating metrics fails."""
    pass