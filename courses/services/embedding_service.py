import chromadb
from sentence_transformers import SentenceTransformer

# Chargement du modèle d'embeddings
model = SentenceTransformer("all-MiniLM-L6-v2")

# Base vectorielle persistante
client = chromadb.PersistentClient(path="vector_db")

collection = client.get_or_create_collection(
    name="courses"
)


def add_chunks(chunks, source):
    """
    Ajoute une liste de chunks dans ChromaDB.
    """

    for i, chunk in enumerate(chunks):

        embedding = model.encode(chunk).tolist()

        collection.add(
            ids=[f"{source}_{i}"],
            embeddings=[embedding],
            documents=[chunk],
            metadatas=[{"source": source}]
        )


def search(query, top_k=5):
    """
    Recherche les passages les plus proches.
    """

    embedding = model.encode(query).tolist()

    results = collection.query(
        query_embeddings=[embedding],
        n_results=top_k
    )

    return results["documents"][0]