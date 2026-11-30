
import chromadb

from sentence_transformers import SentenceTransformer


# Load the same embedding model used during indexing
model = SentenceTransformer("all-MiniLM-L6-v2")


# Connect to our existing persistent database
client = chromadb.PersistentClient(
    path="./knowledge_base/chroma_db"
)

collection = client.get_or_create_collection(
    name="secure_coding_knowledge"
)


def retrieve_documents(question, top_k=3):

    # Convert the user's question into an embedding
    question_embedding = model.encode(
        question
    ).tolist()

    # Search ChromaDB for similar document chunks
    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=min(top_k, collection.count())
    )

    retrieved_documents = []

    if results["documents"]:

        for index, document in enumerate(results["documents"][0]):

            retrieved_documents.append({
                "content": document,
                "source": results["metadatas"][0][index]["source"],
                "distance": results["distances"][0][index]
            })

    return retrieved_documents


if __name__ == "__main__":

    question = "How can I prevent SQL injection attacks?"

    results = retrieve_documents(question)

    print("\nUser Question:", question)
    print("\nRetrieved Security Guidance:")

    for index, result in enumerate(results, start=1):

        print(f"\nResult {index}")
        print("Source:", result["source"])
        print("Distance:", result["distance"])
        print("Content:", result["content"][:500])
