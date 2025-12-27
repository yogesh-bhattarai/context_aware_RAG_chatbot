"""
LangGraph definition for RAG agent
"""
from typing import TypedDict, Annotated, Sequence
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langgraph.graph import StateGraph, END
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
import os

from app.rag.retriever import get_retriever
from app.rag.prompts import get_system_prompt
from app.rag.memory import get_session_store


class GraphState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], "add_messages"]


def create_agent(session_id: str = "default", model_name: str = None):
    """Create a RAG agent using LangGraph with conversation memory"""
    
    # Initialize components
    ollama_base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    # Get model from environment variable or use default
    if model_name is None:
        model_name = os.getenv("OLLAMA_MODEL", "llama3:8b")
    
    llm = ChatOllama(
        model=model_name,
        base_url=ollama_base_url,
        temperature=0
    )
    retriever = get_retriever()
    session_store = get_session_store()
    
    # Get conversation history for this session
    chat_history = session_store.get_session(session_id)
    
    # Define nodes
    def retrieve_node(state: GraphState):
        """Retrieve relevant documents based on the latest user message"""
        messages = state["messages"]
        last_message = messages[-1]
        
        if isinstance(last_message, HumanMessage):
            query = last_message.content
            docs = retriever.invoke(query)
            
            context = "\n\n".join([doc.page_content for doc in docs])
            
            # Store context in state (we'll use it in llm_node)
            # Keep original user message and add context as metadata
            context_message = HumanMessage(
                content=f"Context from documents:\n{context}\n\nUser question: {query}"
            )
            # Return both original message and context (original will be preserved due to add_messages)
            return {"messages": [context_message]}
        return {"messages": []}
    
    def llm_node(state: GraphState):
        """Generate response using LLM with conversation history"""
        messages = state["messages"]
        
        # Get system prompt
        system_prompt = get_system_prompt()
        
        # Get conversation history (previous turns)
        history_messages = chat_history.messages if hasattr(chat_history, 'messages') else []
        
        # Extract original user message (before context was added)
        # The last message should be the context message from retrieve_node
        # We need to find the original user query
        user_query = None
        context_content = None
        
        for msg in reversed(messages):
            if isinstance(msg, HumanMessage):
                content = msg.content
                if "Context from documents:" in content:
                    # Extract user question from context message
                    parts = content.split("User question:")
                    if len(parts) > 1:
                        context_content = parts[0].replace("Context from documents:", "").strip()
                        user_query = parts[1].strip()
                else:
                    user_query = content
                break
        
        # Build message list for LLM
        from langchain_core.messages import SystemMessage
        all_messages = [SystemMessage(content=system_prompt)]
        
        # Add conversation history (previous turns)
        all_messages.extend(history_messages)
        
        # Add current context and question
        if context_content and user_query:
            # Format as a single message with context
            formatted_context = f"Context from documents:\n{context_content}\n\nUser question: {user_query}"
            all_messages.append(HumanMessage(content=formatted_context))
        else:
            # Fallback: use messages as-is
            all_messages.extend(messages)
        
        # Generate response
        response = llm.invoke(all_messages)
        
        # Save to conversation history (save original user query, not context message)
        if user_query:
            chat_history.add_user_message(user_query)
        chat_history.add_ai_message(response.content)
        
        return {"messages": [response]}
    
    # Build graph
    workflow = StateGraph(GraphState)
    
    # Add nodes
    workflow.add_node("retrieve", retrieve_node)
    workflow.add_node("llm", llm_node)
    
    # Add edges
    workflow.set_entry_point("retrieve")
    workflow.add_edge("retrieve", "llm")
    workflow.add_edge("llm", END)
    
    # Compile graph
    app = workflow.compile()
    
    return app

