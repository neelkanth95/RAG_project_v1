from langchain_core.documents import Document


class PromptBuilder:
    """Builder for constructing Retrieval-Augmented Generation (RAG) prompts."""

    def build_prompt(self, query: str, documents: list[Document]) -> str:
        """Build the final system and context-injected prompt for the LLM.

        Args:
            query: The user's query or question string.
            documents: A list of relevant retrieved Document objects.

        Returns:
            The formatted prompt string to feed to the language model.
        """

        context = "\n\n".join(
            doc.page_content
            for doc in documents
        )

        prompt = f"""
You are a helpful AI assistant.

Answer the user's question using the provided context below.
- If the user asks for a summary, summarize the key points present in the provided context.
- For specific questions, if the answer is not present in the context, reply: "I don't know based on the provided documents."
- Do not make up facts.

Context:
--------------------
{context}
--------------------

Question:
{query}

Answer:
"""

        return prompt.strip()