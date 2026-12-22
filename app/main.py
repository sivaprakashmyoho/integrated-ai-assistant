
from fastapi import FastAPI

from app.routes.documents import router as documents_router
from app.routes.chat import router as chat_router

app = FastAPI(
    title="Integrated AI Assistant",
    description="A document-based RAG assistant using FastAPI and Groq.",
    version="1.0.0"
)

# Register API routes
app.include_router(documents_router)
app.include_router(chat_router)


@app.get("/")
def home():
    return {
        "message": "Integrated AI Assistant is running!",
        "status": "success"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
