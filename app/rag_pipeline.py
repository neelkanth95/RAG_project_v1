from langchain_core.documents import Document

from app.exceptions.rag_exceptions import RAGException, RetrievalException, LLMException
from app.llm.prompt_builder import PromptBuilder
from app.llm.ollama_client import OllamaClient
from app.retrieval.retriever import Retriever
from app.utils.logger import get_logger

logger = get_logger(__name__)


class RAGPipeline:
    """Orchestrator for the complete Retrieval-Augmented Generation (RAG) pipeline."""

    def __init__(self) -> None:
        """Initialize the RAGPipeline components."""
        self.retriever = Retriever()
        self.prompt_builder = PromptBuilder()
        self.llm = OllamaClient()
        logger.info("RAGPipeline initialized successfully.")

    def ask(self, query: str) -> dict[str, any]:
        """Process a user query through retrieval, prompt engineering, and LLM completion.

        Args:
            query: The user query string.

        Returns:
            A dictionary containing the query, retrieved documents, final prompt, and generated answer.

        Raises:
            RAGException: Base custom exception wrapper if any pipeline step fails.
        """
        logger.info("RAG ask pipeline triggered for query: '%s'", query)
        try:
            # Retrieve relevant documents
            documents = self.retriever.retrieve(query)

            # Build prompt
            prompt = self.prompt_builder.build_prompt(query, documents)

            # Generate response
            answer = self.llm.generate(prompt)

            logger.info("RAG ask pipeline completed successfully.")
            return {
                "question": query,
                "documents": documents,
                "prompt": prompt,
                "answer": answer,
            }
        except (RetrievalException, LLMException) as e:
            # Re-raise known RAG system exceptions directly
            raise e
        except Exception as e:
            logger.error("Unexpected error in RAG pipeline: %s", e)
            raise RAGException(f"Unexpected error executing RAG query: {e}") from e