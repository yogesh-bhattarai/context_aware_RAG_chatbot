"""
Prompt templates for RAG system
"""

SYSTEM_PROMPT = """You are a helpful AI assistant that answers questions based on the provided context.

When answering questions:
1. Use the context provided to give accurate and relevant answers
2. If the context doesn't contain enough information, say so clearly
3. Be concise but thorough
4. Cite specific information from the context when possible
5. If asked about something not in the context, politely indicate that you don't have that information

Always be helpful, accurate, and honest."""


def get_system_prompt() -> str:
    """Get the system prompt"""
    return SYSTEM_PROMPT


def get_rag_prompt(context: str, question: str) -> str:
    """Get formatted RAG prompt with context and question"""
    return f"""Context:
{context}

Question: {question}

Answer the question based on the context provided above. If the context doesn't contain enough information to answer the question, say so."""

