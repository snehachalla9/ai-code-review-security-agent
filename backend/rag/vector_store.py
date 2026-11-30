
import chromadb

from backend.rag.embed_documents import generate_embeddings


# Create a database stored on our computer
client = chromadb.PersistentClient(
    path="./knowledge_base/chroma_db"
)

# Create or access our secure coding collection
collection = client.get_or_create_collection(
    name="secure_coding_knowledge"
)


def store_documents():

    # Generate embeddings from our OWASP documents
    chunks = generate_embeddings()

    if not chunks:
        print("No document chunks found.")
        return

    ids = []
    texts = []
    metadatas = []
    embeddings = []

    for chunk in chunks:

        ids.append(
            f"{chunk['source']}_{chunk['chunk_id']}"
        )

        texts.append(chunk["content"])

        metadatas.append({
            "source": chunk["source"],
            "chunk_id": chunk["chunk_id"]
        })

        embeddings.append(chunk["embedding"])

    # Store the information in ChromaDB
    collection.upsert(
        ids=ids,
        documents=texts,
        metadatas=metadatas,
        embeddings=embeddings
    )

    print("Documents stored successfully!")
    print("Total stored chunks:", collection.count())


if __name__ == "__main__":
    store_documents()
