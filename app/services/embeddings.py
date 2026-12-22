from chromadb.utils.embedding_functions import DefaultEmbeddingFunction


# Initialize ChromaDB's default embedding model
embedding_function = DefaultEmbeddingFunction()


def get_embedding_function():
    """Return the configured embedding function."""
    return embedding_function