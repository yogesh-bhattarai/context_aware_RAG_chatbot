# RAG LangGraph Bot

A context-aware RAG chatbot built with LangGraph, FastAPI, and ChromaDB. Retrieves information from documents, maintains conversation context, and uses Ollama for LLM inference.

## Features

- 📄 Document ingestion (PDF, TXT)
- 🔍 Vector-based retrieval using ChromaDB
- 🤖 LangGraph state machine for conversation flow
- 💬 Context-aware conversations with session memory
- 🦙 Ollama LLM integration
- 🎨 Web UI
- 🚀 FastAPI backend

## Quick Start

1. Install Dependencies

pip install -r requirements.txt
2. Install Ollama

**Windows:**
- Download from [https://ollama.ai/download](https://ollama.ai/download)
- Install and restart your terminal

**Linux/Mac:**ash
curl -fsSL https://ollama.ai/install.sh | sh
3. Pull Required Models

ollama pull llama3:8b
ollama pull nomic-embed-text
4. Add Documents

Place your PDF or TXT files in `data/docs/` directory.


5. Ingest Documents
h
python -m app.rag.ingest
6. Run the Application

python run.pyOr:

python -m app.main
7. Access the UI

Open your browser and go to: **http://localhost:8000**

## Project Structure
