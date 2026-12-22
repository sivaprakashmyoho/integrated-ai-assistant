import uuid
from pathlib import Path

from app.services.parser import extract_text
from app.services.chunking import create_chunks
from app.services.retrieval import store_chunks


def process_document(file_path: Path, filename: str):
    """Process and store an uploaded document."""

    # Generate unique document ID
    document_id = str(uuid.uuid4())

    # Extract document text
    extracted_pages = extract_text(file_path)

    if not extracted_pages:
        raise ValueError("No readable text found in the document.")

    # Split extracted text into chunks
    chunks = create_chunks(extracted_pages)

    if not chunks:
        raise ValueError("Unable to create document chunks.")

    # Store chunks in ChromaDB
    chunk_count = store_chunks(
        chunks=chunks,
        filename=filename,
        document_id=document_id
    )

    return {
        "document_id": document_id,
        "filename": filename,
        "chunks_created": chunk_count
    }