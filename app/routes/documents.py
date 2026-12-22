
import uuid
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException

from app.config import UPLOAD_DIR, ALLOWED_EXTENSIONS
from app.models.schemas import DocumentResponse, DocumentInfo
from app.services.ingestion import process_document
from app.services.retrieval import collection


router = APIRouter()


@router.post("/documents", response_model=DocumentResponse)
async def upload_document(file: UploadFile = File(...)):
    """Upload and process a PDF or DOCX document."""

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is required."
        )

    filename = Path(file.filename).name
    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=415,
            detail="Only PDF and DOCX files are supported."
        )

    # Generate a unique storage filename
    storage_name = f"{uuid.uuid4()}{extension}"
    file_path = UPLOAD_DIR / storage_name

    try:
        content = await file.read()

        if not content:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty."
            )

        file_path.write_bytes(content)

        result = process_document(
            file_path=file_path,
            filename=filename
        )

        return result

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Document processing failed."
        ) from error

    finally:
        await file.close()


@router.get("/documents", response_model=list[DocumentInfo])
def list_documents():
    """List all uploaded documents."""

    results = collection.get(
        include=["metadatas"]
    )

    documents = {}

    for metadata in results["metadatas"]:
        document_id = metadata["document_id"]

        if document_id not in documents:
            documents[document_id] = {
                "document_id": document_id,
                "filename": metadata["filename"],
                "chunks_created": 0
            }

        documents[document_id]["chunks_created"] += 1

    return list(documents.values())
