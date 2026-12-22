from app.config import CHUNK_SIZE, CHUNK_OVERLAP


def create_chunks(pages):
    """Split extracted document text into overlapping chunks."""

    chunks = []

    for page_data in pages:
        text = page_data["text"]
        page_number = page_data["page"]

        start = 0

        while start < len(text):
            end = start + CHUNK_SIZE

            chunk_text = text[start:end].strip()

            if chunk_text:
                chunks.append({
                    "text": chunk_text,
                    "page": page_number
                })

            start += CHUNK_SIZE - CHUNK_OVERLAP

    return chunks