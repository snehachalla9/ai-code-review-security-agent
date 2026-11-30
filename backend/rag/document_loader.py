from pathlib import Path

# Location of our security documents
DOCUMENTS_DIR = Path("knowledge_base/documents")


def load_documents():
    documents = []

    # Read every Markdown file
    for file_path in DOCUMENTS_DIR.glob("*.md"):

        content = file_path.read_text(encoding="utf-8")

        documents.append({
            "source": file_path.name,
            "content": content
        })

    return documents


def split_into_chunks(text, chunk_size=1000, overlap=150):
    chunks = []

    start = 0

    while start < len(text):
        end = start + chunk_size

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


def load_and_chunk_documents():
    documents = load_documents()

    all_chunks = []

    for document in documents:

        chunks = split_into_chunks(document["content"])

        for index, chunk in enumerate(chunks):

            all_chunks.append({
                "source": document["source"],
                "chunk_id": index,
                "content": chunk
            })

    return all_chunks


if __name__ == "__main__":

    chunks = load_and_chunk_documents()

    print("Documents loaded and chunked successfully!")
    print("Total chunks:", len(chunks))

    for chunk in chunks[:3]:
        print("\n----------------------------")
        print("Source:", chunk["source"])
        print("Chunk ID:", chunk["chunk_id"])
        print("Content:", chunk["content"][:200])