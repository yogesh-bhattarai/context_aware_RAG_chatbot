"""
Vector store initialization and retriever setup
"""
import os
from pathlib import Path
from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.vectorstores import Chroma
import chromadb
from chromadb.config import Settings
from langchain_core.retrievers import BaseRetriever


def get_vector_store(persist_dir: str = None):
    """Initialize and return vector store"""
    if persist_dir is None:
        # Get project root (parent of app directory)
        project_root = Path(__file__).parent.parent.parent
        persist_dir = project_root / "data" / "chroma_db"
    else:
        persist_dir = Path(persist_dir)
        if not persist_dir.is_absolute():
            # If relative path, make it relative to project root
            project_root = Path(__file__).parent.parent.parent
            persist_dir = project_root / persist_dir
    
    persist_path = Path(persist_dir)
    
    if not persist_path.exists():
        raise ValueError(
            f"Vector store not found at {persist_path}. "
            "Please run ingestion first."
        )
    
    # Initialize embeddings (using Ollama or sentence-transformers)
    ollama_base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    embeddings = OllamaEmbeddings(
        model="nomic-embed-text",
        base_url=ollama_base_url
    )
    
    # Create ChromaDB client
    chroma_client = chromadb.PersistentClient(
        path=str(persist_path),
        settings=Settings(anonymized_telemetry=False)
    )
    
    # Get collection
    collection = chroma_client.get_or_create_collection(
        name="rag_documents",
        metadata={"hnsw:space": "cosine"}
    )
    
    # Create LangChain Chroma vector store
    vector_store = Chroma(
        client=chroma_client,
        collection_name="rag_documents",
        embedding_function=embeddings
    )
    
    return vector_store


def get_retriever(k: int = 4, persist_dir: str = None):
    """Get retriever from vector store"""
    vector_store = get_vector_store(persist_dir)
    retriever = vector_store.as_retriever(search_kwargs={"k": k})
    return retriever


if __name__ == "__main__":
    # Test retriever
    retriever = get_retriever()
    results = retriever.invoke("test query")
    print(f"Retrieved {len(results)} documents")

