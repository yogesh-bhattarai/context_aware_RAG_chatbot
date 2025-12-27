"""
Document loading, chunking, and index building
"""
import os
from pathlib import Path
from typing import List
from langchain_community.document_loaders import DirectoryLoader, TextLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.vectorstores import Chroma
import chromadb
from chromadb.config import Settings


def load_documents(data_dir: str = None) -> List:
    """Load documents from directory"""
    if data_dir is None:
        # Get project root (parent of app directory)
        project_root = Path(__file__).parent.parent.parent
        data_dir = project_root / "data" / "docs"
    else:
        data_dir = Path(data_dir)
        if not data_dir.is_absolute():
            # If relative path, make it relative to project root
            project_root = Path(__file__).parent.parent.parent
            data_dir = project_root / data_dir
    
    data_path = Path(data_dir)
    documents = []
    
    if not data_path.exists():
        print(f"Warning: {data_path} does not exist. Creating directory.")
        data_path.mkdir(parents=True, exist_ok=True)
        return documents
    
    # Load PDFs
    pdf_loader = DirectoryLoader(
        str(data_path),
        glob="**/*.pdf",
        loader_cls=PyPDFLoader
    )
    documents.extend(pdf_loader.load())
    
    # Load text files
    text_loader = DirectoryLoader(
        str(data_path),
        glob="**/*.txt",
        loader_cls=TextLoader
    )
    documents.extend(text_loader.load())
    
    return documents


def chunk_documents(documents: List, chunk_size: int = 1000, chunk_overlap: int = 200) -> List:
    """Split documents into chunks"""
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
    )
    
    chunks = text_splitter.split_documents(documents)
    return chunks


def build_index(data_dir: str = None, persist_dir: str = None):
    """Build vector store index from documents"""
    # Resolve paths relative to project root
    if data_dir is None:
        project_root = Path(__file__).parent.parent.parent
        data_dir = project_root / "data" / "docs"
    else:
        data_dir = Path(data_dir)
        if not data_dir.is_absolute():
            project_root = Path(__file__).parent.parent.parent
            data_dir = project_root / data_dir
    
    if persist_dir is None:
        project_root = Path(__file__).parent.parent.parent
        persist_dir = project_root / "data" / "chroma_db"
    else:
        persist_dir = Path(persist_dir)
        if not persist_dir.is_absolute():
            project_root = Path(__file__).parent.parent.parent
            persist_dir = project_root / persist_dir
    
    # Load documents
    print("Loading documents...")
    documents = load_documents(str(data_dir))
    
    if not documents:
        print("No documents found to ingest.")
        return 0
    
    # Chunk documents
    print(f"Chunking {len(documents)} documents...")
    chunks = chunk_documents(documents)
    print(f"Created {len(chunks)} chunks")
    
    # Create embeddings and vector store
    print("Creating vector store...")
    ollama_base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    embeddings = OllamaEmbeddings(
        model="nomic-embed-text",
        base_url=ollama_base_url
    )
    
    # Initialize ChromaDB
    persist_path = Path(persist_dir)
    persist_path.mkdir(parents=True, exist_ok=True)
    
    # Create ChromaDB client
    chroma_client = chromadb.PersistentClient(
        path=str(persist_path),
        settings=Settings(anonymized_telemetry=False)
    )
    
    # Delete existing collection if it exists
    try:
        chroma_client.delete_collection("rag_documents")
    except:
        pass
    
    # Create vector store using LangChain Chroma
    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=str(persist_path),
        collection_name="rag_documents",
        client=chroma_client
    )
    
    print(f"Indexed {len(chunks)} chunks in vector store")
    return len(chunks)


def ingest_documents(data_dir: str = None, persist_dir: str = None):
    """Main ingestion function"""
    return build_index(data_dir, persist_dir)


if __name__ == "__main__":
    # Run ingestion
    count = ingest_documents()
    print(f"Ingestion complete: {count} chunks indexed")

