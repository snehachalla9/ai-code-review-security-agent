
from sentence_transformers import SentenceTransformer

from backend.rag.document_loader import load_and_chunk_documents


# Load the embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")


def generate_embeddings():

    # Step 1: Load our text chunks
    chunks = load_and_chunk_documents()

    # Step 2: Extract the text from each chunk
    texts = [chunk["content"] for chunk in chunks]

    # Step 3: Convert text into numerical vectors
    embeddings = model.encode(
        texts,
        show_progress_bar=True
    )

    # Step 4: Attach each vector to its original chunk
    for index, chunk in enumerate(chunks):
        chunk["embedding"] = embeddings[index].tolist()

    return chunks


if __name__ == "__main__":

    results = generate_embeddings()

    print("\nEmbeddings generated successfully!")
    print("Total embedded chunks:", len(results))

    if results:
        print("Source:", results[0]["source"])
        print("Vector dimensions:", len(results[0]["embedding"]))
        print("First 5 vector values:", results[0]["embedding"][:5])
