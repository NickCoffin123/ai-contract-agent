import numpy as np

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
        embedding = generate_embedding(client, text, "RETRIEVAL_DOCUMENT")
        chunk["embedding"] = embedding

    return chunks

def cosine_similarity(query_embedding, chunk_embedding):
    query_array = np.array(query_embedding)
    chunk_array = np.array(chunk_embedding)

    dot_product = np.dot(chunk_array, query_array)

    magnitude_query = np.linalg.norm(query_array)
    magnitude_chunk = np.linalg.norm(chunk_array)

    if magnitude_chunk == 0 or magnitude_query == 0:
        return 0.0

    result = dot_product / (magnitude_query * magnitude_chunk)

    return result

def semantic_search(client, query, document_index, top_k = 3):
    query_embedding = generate_embedding(client, query, "RETRIEVAL_QUERY")

    results = []

    for chunk in document_index:
        similarity_score = cosine_similarity(query_embedding, chunk["embedding"])
        results.append({
            "source":chunk["source"],
            "text":chunk["text"],
            "similarity_score":float(similarity_score)
        })

    results.sort(key=lambda result: result["similarity_score"], reverse=True)

    return results[:top_k]