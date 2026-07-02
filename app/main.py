import time

from app.exceptions.rag_exceptions import RAGException
from app.evaluation.evaluator import Evaluator
from app.rag_pipeline import RAGPipeline
from app.utils.logger import get_logger

logger = get_logger(__name__)


def main() -> None:
    """Run the interactive console RAG Q&A session.

    Triggers prompt loop for user questions, pipes queries through the RAG pipeline,
    computes latency and quality evaluation metrics, and handles exceptions gracefully.
    """
    print("=" * 60)
    print("RAG Assistant Ready")
    print("=" * 60)

    try:
        pipeline = RAGPipeline()
        evaluator = Evaluator()
    except Exception as e:
        logger.critical("Failed to initialize RAG components: %s", e)
        print(f"\nCRITICAL ERROR: Failed to start RAG components: {e}")
        return

    while True:
        try:
            question = input("\nAsk a question ('exit' to quit): ")

            if question.strip().lower() == "exit":
                print("Exiting RAG assistant. Goodbye!")
                break

            if not question.strip():
                continue

            start = time.perf_counter()
            result = pipeline.ask(question)
            latency = time.perf_counter() - start

            metrics = evaluator.evaluate(
                question=result["question"],
                documents=result["documents"],
                answer=result["answer"],
                latency=latency,
            )

            print("\nAnswer")
            print("-" * 60)
            print(result["answer"])

            print("\nMetrics")
            print("-" * 60)
            for key, value in metrics.items():
                print(f"{key}: {value}")

        except RAGException as e:
            logger.error("RAG pipeline query execution error: %s", e)
            print(f"\nError: {e}")
        except KeyboardInterrupt:
            print("\nExiting RAG assistant. Goodbye!")
            break
        except Exception as e:
            logger.error("Unexpected error in main shell: %s", e)
            print(f"\nAn unexpected error occurred: {e}")


if __name__ == "__main__":
    main()