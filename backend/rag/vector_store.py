from contextlib import contextmanager
from pathlib import Path
from threading import RLock

from qdrant_client import QdrantClient, models

from backend.core.config import settings

BASE_DIR = Path(__file__).resolve().parents[2]
VECTOR_STORE_PATH = BASE_DIR / "data" / "vector_store"

_lock = RLock()


@contextmanager
def get_vector_client():

    VECTOR_STORE_PATH.mkdir(
        parents=True,
        exist_ok=True,
    )

    with _lock:
        client = QdrantClient(
            path=str(VECTOR_STORE_PATH)
        )

        try:
            yield client
        finally:
            client.close()


def ensure_collection(client: QdrantClient) -> None:

    collection = settings.qdrant_collection

    if not client.collection_exists(collection):

        client.create_collection(
            collection_name=collection,
            vectors_config=models.VectorParams(
                size=settings.embedding_dimension,
                distance=models.Distance.COSINE,
            ),
        )

    info = client.get_collection(collection)
    config = info.config.params.vectors

    if (
        not isinstance(config, models.VectorParams)
        or config.size != settings.embedding_dimension
        or config.distance != models.Distance.COSINE
    ):
        raise RuntimeError(
            "Collection vector configuration mismatch"
        )


def get_collection_stats() -> dict:

    with get_vector_client() as client:

        ensure_collection(client)

        info = client.get_collection(
            settings.qdrant_collection
        )

        return {
            "collection": settings.qdrant_collection,
            "points_count": info.points_count,
            "dimensions": settings.embedding_dimension,
            "distance": "cosine",
            "status": str(info.status),
        }
