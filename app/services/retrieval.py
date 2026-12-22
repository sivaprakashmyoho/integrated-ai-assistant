import chromadb

from app.config import CHROMA_DIR
from app.services.embeddings import get_embedding_function


# Initialize persistent ChromaDB client
client = chromadb.PersistentClient(
    path=str(CHROMA_DIR)
)

# Get embedding function
embedding_function = get_embedding_function()

# Create or connect to document collection
collection = client.get_or_create_collection(
    name="documents",
    embedding_function=embedding_function
)


def store_chunks(chunks, filename, document_id):
    """Store document chunks in ChromaDB."""

    if not chunks:
        return 0

    ids = [
        f"{document_id}_{index}"
        for index in range(len(chunks))
    ]

    documents = [
        chunk["text"]
        for chunk in chunks
    ]

    metadatas = [
        {
            "filename": filename,
            "page": chunk["page"] if chunk["page"] is not None else 0,
            "document_id": document_id
        }
        for chunk in chunks
    ]

    collection.add(
        ids=ids,
        documents=documents,
        metadatas=metadatas
    )

    return len(chunks)


def search_chunks(query, top_k=5):
    """Retrieve relevant chunks from ChromaDB."""

    if collection.count() == 0:
        return []

    results = collection.query(
        query_texts=[query],
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"]
    )

    retrieved_chunks = []

    for index, text in enumerate(results["documents"][0]):
        retrieved_chunks.append({
            "text": text,
            "filename": results["metadatas"][0][index]["filename"],
            "page": results["metadatas"][0][index]["page"],
            "document_id": results["metadatas"][0][index]["document_id"],
            "distance": results["distances"][0][index]
        })

    return retrieved_chunks