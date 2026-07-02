from ollama import Client

from app.config.settings import OLLAMA_HOST, OLLAMA_MODEL
from app.exceptions.rag_exceptions import LLMException
from app.utils.logger import get_logger

logger = get_logger(__name__)


class OllamaClient:
    """Client for generating completions using a local Ollama server."""

    def __init__(
        self,
        model: str = OLLAMA_MODEL,
        host: str = OLLAMA_HOST,
    ) -> None:
        """Initialize the OllamaClient.

        Args:
            model: The name of the LLM model to run.
            host: The Ollama server endpoint.
        """
        self.model = model
        self.client = Client(host=host)
        logger.info("Initialized Ollama client for model: %s at %s", model, host)

    def generate(self, prompt: str) -> str:
        """Generate a response text based on the provided prompt string.

        Args:
            prompt: The input prompt string.

        Returns:
            The generated response string.

        Raises:
            LLMException: If communication with Ollama fails or the model returns an error.
        """
        if not prompt:
            raise LLMException("Prompt cannot be empty.")

        try:
            logger.info("Generating text response using Ollama model: %s", self.model)
            response = self.client.generate(
                model=self.model,
                prompt=prompt,
                stream=False,
            )
            generated_text = (
                response.response if hasattr(response, "response") else response["response"]
            )
            logger.info("Successfully generated text response.")
            return generated_text
        except Exception as e:
            logger.error("Ollama generation failed: %s", e)
            raise LLMException(
                f"Failed to connect to Ollama or generate text with model '{self.model}': {e}"
            ) from e