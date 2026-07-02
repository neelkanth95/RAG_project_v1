from langchain_core.documents import Document

from app.exceptions.rag_exceptions import EvaluationException
from app.utils.logger import get_logger

logger = get_logger(__name__)


class Evaluator:
    """Evaluator for computing operational and quality metrics on RAG pipelines."""

    def evaluate(
        self,
        question: str,
        documents: list[Document],
        answer: str,
        latency: float,
    ) -> dict[str, any]:
        """Evaluate a single query-answer turn and compute metrics.

        Args:
            question: The user query string.
            documents: The list of retrieved document chunks.
            answer: The generated answer string.
            latency: The query response latency in seconds.

        Returns:
            A dictionary containing computed metrics (retrieval count, lengths, sizes, latency).

        Raises:
            EvaluationException: If metric calculations fail.
        """
        try:
            logger.info("Evaluating query-answer turn metrics.")
            return {
                "question": question,
                "retrieval_count": self._retrieval_count(documents),
                "context_length": self._context_length(documents),
                "average_chunk_size": self._average_chunk_size(documents),
                "answer_length": self._answer_length(answer),
                "latency": latency,
            }
        except Exception as e:
            logger.error("Failed to compute evaluation metrics: %s", e)
            raise EvaluationException(f"Evaluation metrics calculation failed: {e}") from e

    def _retrieval_count(self, documents: list[Document]) -> int:
        """Count the number of retrieved document chunks."""
        return len(documents)

    def _context_length(self, documents: list[Document]) -> int:
        """Compute the total word count across all retrieved document chunks."""
        return sum(len(doc.page_content.split()) for doc in documents)

    def _average_chunk_size(self, documents: list[Document]) -> float:
        """Compute the average word count per chunk."""
        if not documents:
            return 0.0

        total_words = self._context_length(documents)
        return total_words / len(documents)

    def _answer_length(self, answer: str) -> int:
        """Compute the word count of the generated answer."""
        if not answer:
            return 0
        return len(answer.split())