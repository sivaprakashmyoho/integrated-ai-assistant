
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.documents import router as documents_router
from app.routes.chat import router as chat_router

app = FastAPI(
    title="Integrated AI Assistant",
    description="A document-based RAG assistant using FastAPI and Groq.",
    version="1.0.0"
)

# Configure CORS for local frontend development
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"]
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
