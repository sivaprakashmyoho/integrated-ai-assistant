import pymupdf
from docx import Document
from pathlib import Path


def extract_pdf(file_path: Path):
    """Extract text and page numbers from a PDF file."""

    extracted_pages = []

    with pymupdf.open(file_path) as pdf:
        for page_number, page in enumerate(pdf, start=1):
            text = page.get_text()

            if text.strip():
                extracted_pages.append({
                    "page": page_number,
                    "text": text
                })

    return extracted_pages


def extract_docx(file_path: Path):
    """Extract text from a Word document."""

    document = Document(file_path)

    text = "\n".join(
        paragraph.text
        for paragraph in document.paragraphs
        if paragraph.text.strip()
    )

    if not text.strip():
        return []

    return [{
        "page": None,
        "text": text
    }]


def extract_text(file_path: Path):
    """Choose the correct parser based on file extension."""

    extension = file_path.suffix.lower()

    if extension == ".pdf":
        return extract_pdf(file_path)

    elif extension == ".docx":
        return extract_docx(file_path)

    else:
        raise ValueError("Unsupported file format")