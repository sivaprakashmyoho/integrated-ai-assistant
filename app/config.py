
import os
from pathlib import Path
from dotenv import load_dotenv

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables
load_dotenv(BASE_DIR / ".env")

# Groq configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

# Storage directories
UPLOAD_DIR = BASE_DIR / "uploads"
CHROMA_DIR = BASE_DIR / "data" / "chroma_db"

# Create storage directories
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
CHROMA_DIR.mkdir(parents=True, exist_ok=True)

# Document configuration
ALLOWED_EXTENSIONS = {".pdf", ".docx"}

# Chunking configuration
CHUNK_SIZE = 500
CHUNK_OVERLAP = 100

# Retrieval configuration
TOP_K = 5
RETRIEVAL_DISTANCE_THRESHOLD = 1.2