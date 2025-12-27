# RAG LangGraph Bot

A **Context-Aware** Retrieval-Augmented Generation (RAG) chatbot built with LangGraph, FastAPI, and ChromaDB. This bot retrieves relevant information from documents, maintains conversational context across turns, and uses Ollama for LLM inference.

## Features

- 📄 Document ingestion (PDF, TXT)
- 🔍 Vector-based document retrieval using ChromaDB
- 🤖 LangGraph-based state machine for conversation flow
- 💬 **Context-aware conversations** - maintains history across turns
- 💾 Session memory (in-memory or Redis)
- 🦙 **Ollama LLM integration** - works with any Ollama model
- 🎨 Modern web UI
- 🚀 FastAPI backend

## Project Structure

```
rag-langgraph-bot/
├── app/
│   ├── main.py              # FastAPI entry point
│   ├── graph.py             # LangGraph definition
│   ├── rag/
│   │   ├── ingest.py        # Document loading + chunking + index building
│   │   ├── retriever.py     # Vector store initialization + retriever
│   │   ├── prompts.py       # Prompt templates
│   │   └── memory.py        # Session store (dict/redis)
│   └── ui/
│       ├── index.html       # Web UI
│       ├── app.js           # Frontend JavaScript
│       └── style.css        # Styling
├── data/
│   ├── docs/                # Raw documents (PDF, TXT)
│   └── chroma_db/           # Persisted vector store
├── requirements.txt
└── README.md
```

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Install and Setup Ollama

#### Windows Installation:

1. **Download Ollama for Windows:**
   - Visit [https://ollama.ai/download](https://ollama.ai/download)
   - Download the Windows installer (OllamaSetup.exe)
   - Run the installer and follow the setup wizard

2. **Verify Installation:**
   - Open a new PowerShell or Command Prompt window
   - Run: `ollama --version` to verify it's installed

3. **Pull Required Models:**
   ```bash
   # Pull the main LLM model (choose one)
   ollama pull llama3:8b  # Recommended - default model
   # OR
   ollama pull llama2
   # OR
   ollama pull mistral
   # OR
   ollama pull phi
   
   # Pull the embedding model (required for vector store)
   ollama pull nomic-embed-text
   ```

4. **Start Ollama Service:**
   - On Windows, Ollama usually runs as a service automatically
   - If not running, you can start it from the Start Menu or run: `ollama serve`

#### Linux/Mac Installation:

```bash
# Install using the official script
curl -fsSL https://ollama.ai/install.sh | sh

# Then pull models
ollama pull llama3:8b  # or llama2, mistral, etc.
ollama pull nomic-embed-text
```

**Note:** After installation, you may need to restart your terminal/PowerShell for the `ollama` command to be available.

### 3. Set Environment Variables (Optional)

Create a `.env` file or set environment variables:

```bash
export OLLAMA_BASE_URL="http://localhost:11434"  # Default Ollama URL
export OLLAMA_MODEL="llama3:8b"  # Default model (can be llama2, mistral, phi, etc.)
export REDIS_URL="redis://localhost:6379"  # Optional, for Redis session store
```

**Windows PowerShell:**
```powershell
$env:OLLAMA_BASE_URL="http://localhost:11434"
$env:OLLAMA_MODEL="llama3:8b"
```

**Windows Command Prompt:**
```cmd
set OLLAMA_BASE_URL=http://localhost:11434
set OLLAMA_MODEL=llama3:8b
```

### 4. Add Documents

Place your documents (PDF or TXT files) in the `data/docs/` directory:

```bash
mkdir -p data/docs
# Copy your PDF/TXT files to data/docs/
```

### 5. Ingest Documents

**Important:** Make sure you're in the project root directory (`rag-langgraph-bot`).

Run the ingestion script to process and index your documents:

```bash
# From the project root directory
python -m app.rag.ingest
```

Or use the API endpoint after starting the server:

```bash
curl -X POST http://localhost:8000/ingest
```

### 6. Run the Application

**Important:** Make sure you're in the project root directory (`rag-langgraph-bot`) when running these commands.

Start the FastAPI server:

```bash
# Make sure you're in rag-langgraph-bot directory
cd rag-langgraph-bot

# Run the application
python -m app.main
```

Or using the simple run script:

```bash
# From the project root directory
python run.py
```

Or using uvicorn directly:

```bash
# From the project root directory
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Windows PowerShell:**
```powershell
# Navigate to project directory
cd C:\Users\yogass\Desktop\metasolutioons\rag-langgraph-bot

# Activate virtual environment (if using one)
.\venv\Scripts\Activate.ps1

# Run the application
python -m app.main
```

### 7. Access the UI

Open your browser and navigate to:

```
http://localhost:8000
```

## Context-Aware Conversations

The chatbot maintains conversation context across multiple turns:

- **Session-based memory**: Each conversation session maintains its own history
- **Multi-turn context**: The bot remembers previous messages in the conversation
- **Contextual retrieval**: Document retrieval considers the conversation flow
- **Persistent sessions**: Sessions persist across API calls using the same `session_id`

Example conversation flow:
1. User: "What is machine learning?"
2. Bot: [Provides answer from documents]
3. User: "Can you give me more details about that?"
4. Bot: [Understands "that" refers to machine learning from context]

## API Endpoints

### POST `/chat`

Send a chat message and get a response.

**Request:**
```json
{
  "message": "What is the document about?",
  "session_id": "optional-session-id"
}
```

**Response:**
```json
{
  "response": "The document discusses...",
  "session_id": "session-id"
}
```

### POST `/ingest`

Trigger document ingestion.

**Response:**
```json
{
  "status": "success",
  "message": "Ingested 42 documents"
}
```

## Configuration

### Session Store

By default, the bot uses an in-memory dictionary for session storage. To use Redis:

1. Install and run Redis
2. Set `REDIS_URL` environment variable
3. Update `memory.py` to use Redis:

```python
store = get_session_store(use_redis=True)
```

### Vector Store

The vector store uses ChromaDB with Ollama embeddings (nomic-embed-text). The store is persisted in `data/chroma_db/`.

### Ollama Model Configuration

By default, the bot uses `llama3:8b`. You can change the model in several ways:

**Option 1: Environment Variable (Recommended)**
```bash
export OLLAMA_MODEL="llama3:8b"  # or llama2, mistral, phi, etc.
```

**Option 2: Modify code in `app/main.py`:**
```python
agent = create_agent(session_id=session_id, model_name="llama3:8b")
```

**Option 3: Pass model name when creating agent:**
```python
from app.graph import create_agent
agent = create_agent(session_id="my_session", model_name="mistral")
```

Available models depend on what you've pulled with Ollama. Common options:
- `llama3:8b` (default, recommended)
- `llama3`
- `llama2`
- `mistral`
- `codellama`
- `phi`

**Note:** Make sure you've pulled the model first:
```bash
ollama pull llama3:8b
```

### Retriever Settings

Adjust the number of retrieved documents in `app/rag/retriever.py`:

```python
retriever = get_retriever(k=4)  # Change k to retrieve more/fewer documents
```

## Development

### Running Tests

```bash
# Test retriever
python -m app.rag.retriever

# Test ingestion
python -m app.rag.ingest
```

### Adding New Document Types

Extend `app/rag/ingest.py` to support additional file types:

```python
from langchain_community.document_loaders import Docx2txtLoader

# Add DOCX loader
docx_loader = DirectoryLoader(
    str(data_path),
    glob="**/*.docx",
    loader_cls=Docx2txtLoader
)
```

## Troubleshooting

### ModuleNotFoundError: No module named 'app'

If you see this error, it means Python can't find the `app` module. Here's how to fix it:

**Solution 1: Run from project root (Recommended)**
```bash
# Make sure you're in the rag-langgraph-bot directory
cd rag-langgraph-bot

# Verify you see: app/, data/, requirements.txt
ls  # or dir on Windows

# Then run:
python -m app.main
```

**Solution 2: Use the run.py script (Easiest)**
```bash
# From project root - this script handles the path automatically
python run.py
```

**Solution 3: Set PYTHONPATH (Windows)**
```powershell
# From project root
$env:PYTHONPATH = (Get-Location).Path
python -m app.main
```

**Solution 4: Set PYTHONPATH (Linux/Mac)**
```bash
# From project root
export PYTHONPATH=$(pwd)
python -m app.main
```

**Common mistakes:**
- ❌ Running from inside the `app/` directory
- ❌ Running `python app/main.py` directly
- ✅ Running `python -m app.main` from project root

### Vector Store Not Found

If you see "Vector store not found", run the ingestion step first:

```bash
python -m app.rag.ingest
```

### Ollama "command not found" Error

If you see `bash: ollama: command not found` or `'ollama' is not recognized`:

**Windows:**
1. Make sure Ollama is installed from [https://ollama.ai/download](https://ollama.ai/download)
2. **Restart your terminal/PowerShell** after installation (required for PATH to update)
3. If still not found, check if Ollama is in your PATH:
   ```powershell
   # Check if Ollama executable exists
   Test-Path "C:\Users\$env:USERNAME\AppData\Local\Programs\Ollama\ollama.exe"
   ```
4. You can also use the full path or add Ollama to your PATH manually

**Linux/Mac:**
1. Make sure you've run the installation script
2. Restart your terminal
3. Check if it's in PATH: `which ollama`

### Ollama Connection Errors

Make sure Ollama is running:

```bash
# Check if Ollama is running
ollama list

# If not running, start Ollama service
# On Linux/Mac: ollama serve
# On Windows: Start Ollama from the Start Menu or run:
# Start-Process "C:\Users\$env:USERNAME\AppData\Local\Programs\Ollama\ollama.exe"
```

### Model Not Found

If you see model errors, make sure you've pulled the model:

```bash
ollama pull llama2
ollama pull nomic-embed-text
```

### Redis Connection Issues

If Redis is not available, the bot will automatically fall back to in-memory storage.

## License

MIT

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

