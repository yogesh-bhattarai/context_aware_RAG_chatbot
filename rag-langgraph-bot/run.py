import sys
import os

# Add project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

if __name__ == "__main__":
    import uvicorn
    
    print("Starting RAG LangGraph Bot...")
    print("Access the UI at: http://localhost:8000")
    print("Press Ctrl+C to stop the server")
    
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)