import json
from pathlib import Path
from time import perf_counter

from backend.core.config import settings
from backend.rag.document_loader import load_knowledge_base
from backend.rag.embeddings import embedding_service
from backend.rag.text_splitter import split_documents

BASE_DIR = Path(__file__).resolve().parents[1]

OUTPUT_PATH = (
    BASE_DIR
    / "data"
    / "processed"
    / "chunks"
    / "embeddings.json"
)


def ingest_documents() -> None:

    start = perf_counter()

    documents = load_knowledge_base()
    chunks = split_documents(documents)

    if not chunks:
        raise RuntimeError("No document chunks found")

    print("Documents:", len(documents))
    print("Chunks:", len(chunks))
    print("Generating embeddings...")

    vectors = embedding_service.embed_documents(
        [chunk.page_content for chunk in chunks]
    )

    records = []

    for chunk, vector in zip(chunks, vectors, strict=True):

        records.append({
            "chunk_id": chunk.metadata["chunk_id"],
            "content": chunk.page_content,
            "metadata": chunk.metadata,
            "embedding": vector,
        })

    payload = {
        "embedding_model": settings.embedding_model,
        "embedding_dimension": settings.embedding_dimension,
        "document_count": len(documents),
        "chunk_count": len(records),
        "records": records,
    }

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    temporary_path = OUTPUT_PATH.with_suffix(".tmp")

    temporary_path.write_text(
        json.dumps(payload, ensure_ascii=False),
        encoding="utf-8",
    )

    temporary_path.replace(OUTPUT_PATH)

    print("Embedding vectors:", len(vectors))
    print("Vector dimensions:", len(vectors[0]))
    print("Saved to:", OUTPUT_PATH)
    print("Elapsed seconds:", round(
        perf_counter() - start, 2
    ))
    print("Document ingestion completed successfully.")


if __name__ == "__main__":
    ingest_documents()
