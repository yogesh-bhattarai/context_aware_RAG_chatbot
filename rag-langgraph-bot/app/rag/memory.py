"""
Session store for conversation memory (dict/redis)
"""
import os
from typing import Dict, Optional
import redis
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_community.chat_message_histories import ChatMessageHistory


# In-memory store (fallback)
_memory_store: Dict[str, ChatMessageHistory] = {}


def get_session_store(use_redis: bool = False, redis_url: Optional[str] = None):
    """Get session store (dict or redis)"""
    if use_redis:
        redis_url = redis_url or os.getenv("REDIS_URL", "redis://localhost:6379")
        try:
            redis_client = redis.from_url(redis_url)
            redis_client.ping()
            return RedisSessionStore(redis_client)
        except Exception as e:
            print(f"Redis connection failed: {e}. Falling back to in-memory store.")
            return DictSessionStore()
    else:
        return DictSessionStore()


class DictSessionStore:
    """In-memory session store using dictionary"""
    
    def __init__(self):
        self.store: Dict[str, ChatMessageHistory] = {}
    
    def get_session(self, session_id: str) -> ChatMessageHistory:
        """Get or create session"""
        if session_id not in self.store:
            self.store[session_id] = ChatMessageHistory()
        return self.store[session_id]
    
    def clear_session(self, session_id: str):
        """Clear session"""
        if session_id in self.store:
            del self.store[session_id]


class RedisSessionStore:
    """Redis-based session store"""
    
    def __init__(self, redis_client: redis.Redis):
        self.redis_client = redis_client
    
    def get_session(self, session_id: str) -> ChatMessageHistory:
        """Get or create session from Redis"""
        # For simplicity, using in-memory with Redis key tracking
        # In production, you'd serialize/deserialize messages
        if not self.redis_client.exists(f"session:{session_id}"):
            history = ChatMessageHistory()
            self.redis_client.set(f"session:{session_id}", "initialized")
            return history
        return ChatMessageHistory()
    
    def clear_session(self, session_id: str):
        """Clear session from Redis"""
        self.redis_client.delete(f"session:{session_id}")


if __name__ == "__main__":
    # Test session store
    store = get_session_store()
    session = store.get_session("test")
    print(f"Session store type: {type(store)}")

