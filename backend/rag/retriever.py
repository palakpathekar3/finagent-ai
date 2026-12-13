from pydantic import BaseModel, Field

from backend.core.config import settings
from backend.rag.embeddings import embedding_service
from backend.rag.vector_store import (
    ensure_collection,
    get_vector_client,
)


class RetrievedChunk(BaseModel):

    chunk_id: str
    source: str
    content: str
    score: float
    page: int | None = None
    chunk_index: int = Field(ge=0)


class SemanticRetriever:

    def retrieve(
        self,
        query: str,
        top_k: int | None = None,
    ) -> list[RetrievedChunk]:

        query = query.strip()

        if not query:
            raise ValueError("Query cannot be empty")

        limit = (
            settings.rag_top_k
            if top_k is None
            else top_k
        )

        if not 1 <= limit <= 20:
            raise ValueError("Top K must be between 1 and 20")

        query_vector = embedding_service.embed_query(
            query
        )

        with get_vector_client() as client:

            ensure_collection(client)

            response = client.query_points(
                collection_name=settings.qdrant_collection,
                query=query_vector,
                limit=limit,
                with_payload=True,
                with_vectors=False,
            )

        results = []

        for point in response.points:

            payload = point.payload or {}
            metadata = payload.get("metadata", {})

            results.append(
                RetrievedChunk(
                    chunk_id=payload["chunk_id"],
                    source=metadata["source"],
                    content=payload["content"],
                    score=float(point.score),
                    page=metadata.get("page"),
                    chunk_index=metadata["chunk_index"],
                )
            )

        return results


semantic_retriever = SemanticRetriever()
