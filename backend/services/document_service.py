import json
from collections import Counter
from pathlib import Path

from backend.core.config import settings
from backend.models.document import (
    DocumentCatalogue,
    DocumentInfo,
    KnowledgeBaseStats,
)
from backend.rag.document_loader import (
    KNOWLEDGE_DIR,
    SUPPORTED_EXTENSIONS,
    load_document,
)
from backend.rag.vector_store import (
    VECTOR_STORE_PATH,
    ensure_collection,
    get_vector_client,
)

BASE_DIR = Path(__file__).resolve().parents[2]

EMBEDDINGS_PATH = (
    BASE_DIR
    / "data"
    / "processed"
    / "chunks"
    / "embeddings.json"
)


class DocumentService:

    def get_catalogue(self) -> DocumentCatalogue:

        generated_counts = Counter()
        indexed_counts = Counter()

        if not EMBEDDINGS_PATH.is_file():
            raise RuntimeError(
                "Document embeddings are unavailable"
            )

        payload = json.loads(
            EMBEDDINGS_PATH.read_text(encoding="utf-8")
        )

        records = payload["records"]

        for record in records:
            source = record["metadata"]["source"]
            generated_counts[source] += 1

        with get_vector_client() as client:

            ensure_collection(client)

            collection = client.get_collection(
                settings.qdrant_collection
            )

            offset = None

            while True:

                points, offset = client.scroll(
                    collection_name=settings.qdrant_collection,
                    limit=100,
                    offset=offset,
                    with_payload=True,
                    with_vectors=False,
                )

                for point in points:

                    metadata = (
                        point.payload or {}
                    ).get("metadata", {})

                    source = metadata.get("source")

                    if source:
                        indexed_counts[source] += 1

                if offset is None:
                    break

            indexed_vectors = client.count(
                collection_name=settings.qdrant_collection,
                exact=True,
            ).count

        documents = []

        for path in sorted(KNOWLEDGE_DIR.iterdir()):

            if not path.is_file():
                continue

            if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
                continue

            loaded = load_document(path)

            word_count = sum(
                len(doc.page_content.split())
                for doc in loaded
            )

            documents.append(
                DocumentInfo(
                    filename=path.name,
                    file_type=path.suffix.lstrip("."),
                    size_bytes=path.stat().st_size,
                    word_count=word_count,
                    chunk_count=generated_counts[path.name],
                    indexed_chunks=indexed_counts[path.name],
                )
            )

        storage_bytes = sum(
            path.stat().st_size
            for path in VECTOR_STORE_PATH.rglob("*")
            if path.is_file()
        )

        stats = KnowledgeBaseStats(
            total_documents=len(documents),
            total_chunks=len(records),
            indexed_vectors=indexed_vectors,
            embedding_dimension=settings.embedding_dimension,
            embedding_model=settings.embedding_model,
            collection_name=settings.qdrant_collection,
            database_status=str(collection.status),
            distance_metric="cosine",
            storage_bytes=storage_bytes,
        )

        return DocumentCatalogue(
            stats=stats,
            documents=documents,
        )


document_service = DocumentService()
