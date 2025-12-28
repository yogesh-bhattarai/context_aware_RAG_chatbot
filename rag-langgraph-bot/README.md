# RAG LangGraph Bot

A context-aware RAG chatbot using **LangGraph**, **FastAPI**, and **Ollama**. It retrieves document info and remembers conversation history.

## Prerequisites
1. **Python 3.8+**
2. **Ollama** installed and running:
   ```bash
   ollama pull llama3:8b
   ollama pull nomic-embed-text
   ollama serve
   ```

## Quick Start

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Add Documents**
   - Place PDF/TXT files in `data/docs/`.

3. **Ingest Data**
   ```bash
   python -m app.rag.ingest
   ```

4. **Run Server**
   ```bash
   python run.py
   ```

5. **Chat**
   - Open browser: [http://localhost:8000](http://localhost:8000)
   - API: `POST /chat` with JSON `{"message": "...", "session_id": "test"}`
