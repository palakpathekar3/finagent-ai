import json
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from qdrant_client import models

from backend.core.config import settings
from backend.rag.vector_store import (
    ensure_collection,
    get_vector_client,
)

BASE_DIR = Path(__file__).resolve().parents[1]

EMBEDDINGS_PATH = (
    BASE_DIR
    / "data"
    / "processed"
    / "chunks"
    / "embeddings.json"
)


def index_vectors() -> None:

    payload = json.loads(
        EMBEDDINGS_PATH.read_text(encoding="utf-8")
    )

    if payload["embedding_model"] != settings.embedding_model:
        raise RuntimeError("Embedding model mismatch")

    if payload["embedding_dimension"] != settings.embedding_dimension:
        raise RuntimeError("Embedding dimension mismatch")

    points = []
    skipped = 0

    for record in payload["records"]:

        content = record["content"].strip()

        # Exclude standalone disclaimer chunks.
        if content.startswith(
            "---\nDocument type:"
        ):
            skipped += 1
            continue

        vector = record["embedding"]

        if len(vector) != settings.embedding_dimension:
            raise ValueError("Invalid vector dimensions")

        point_id = str(
            uuid5(
                NAMESPACE_URL,
                record["chunk_id"],
            )
        )

        points.append(
            models.PointStruct(
                id=point_id,
                vector=vector,
                payload={
                    "content": content,
                    "metadata": record["metadata"],
                    "chunk_id": record["chunk_id"],
                    "embedding_model": (
                        settings.embedding_model
                    ),
                },
            )
        )

    if not points:
        raise RuntimeError("No valid points to index")

    with get_vector_client() as client:

        ensure_collection(client)

        client.upsert(
            collection_name=settings.qdrant_collection,
            points=points,
            wait=True,
        )

        count = client.count(
            collection_name=settings.qdrant_collection,
            exact=True,
        ).count

    print("Original chunks:", len(payload["records"]))
    print("Disclaimer chunks skipped:", skipped)
    print("Indexed points:", len(points))
    print("Total stored points:", count)
    print("Qdrant indexing completed successfully.")


if __name__ == "__main__":
    index_vectors()
