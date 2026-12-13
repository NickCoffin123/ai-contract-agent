from pathlib import Path
from google.genai import types

def load_documents():
    directory = Path("documents")
    meta = []
    for file in directory.glob("*.txt"):
        contents = file.read_text()
        split_contents = contents.split("\n\n")


        for content in split_contents:
            meta.append({
                "source": file.stem,
                "text": content
            })

    return meta

def generate_embedding(client, text, task_type):
    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=text,
        config=types.EmbedContentConfig(
            task_type=task_type
        )
    )

    return response.embeddings[0].values

def build_document_index(client):
    chunks = load_documents()
    for chunk in chunks:
        text = f"{chunk['source']}: {chunk['text']}"
        embedding = generate_embedding(client, text, chunk["RETRIEVAL_DOCUMENT"])
        chunk["embedding"] = embedding

    return chunks