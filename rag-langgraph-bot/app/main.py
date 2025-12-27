"""
FastAPI entry point for RAG LangGraph Bot
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional
import os

from app.graph import create_agent
from app.rag.memory import get_session_store
from langchain_core.messages import HumanMessage

app = FastAPI(title="RAG LangGraph Bot")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
static_dir = os.path.join(os.path.dirname(__file__), "ui")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    session_id: str


@app.get("/")
async def read_root():
    """Serve the main UI"""
    ui_path = os.path.join(os.path.dirname(__file__), "ui", "index.html")
    if os.path.exists(ui_path):
        return FileResponse(ui_path)
    return {"message": "RAG LangGraph Bot API"}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Handle chat requests with conversation context"""
    try:
        # Get or create session (use provided or generate consistent one)
        session_id = request.session_id or "default"
        
        # Create agent with session (reuses conversation history)
        agent = create_agent(session_id=session_id)
        
        # Invoke agent with user message
        result = agent.invoke({"messages": [HumanMessage(content=request.message)]})
        
        # Extract response
        if isinstance(result, dict) and "messages" in result:
            messages = result["messages"]
            if messages and hasattr(messages[-1], "content"):
                response_text = messages[-1].content
            else:
                response_text = str(messages[-1]) if messages else "No response generated"
        else:
            response_text = str(result)
        
        return ChatResponse(response=response_text, session_id=session_id)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/ingest")
async def ingest_documents():
    """Trigger document ingestion"""
    try:
        from app.rag.ingest import ingest_documents as ingest
        
        result = ingest()
        return {"status": "success", "message": f"Ingested {result} documents"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

