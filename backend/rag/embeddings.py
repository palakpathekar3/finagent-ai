from math import isfinite

from google import genai
from google.genai import types

from backend.core.config import settings


class EmbeddingService:

    def _embed(
        self,
        texts: list[str],
        task_type: str,
    ) -> list[list[float]]:

        if not texts:
            return []

        if any(not text.strip() for text in texts):
            raise ValueError("Embedding text cannot be empty")

        if not settings.gemini_api_key:
            raise RuntimeError("Gemini API key is missing")

        vectors = []

        with genai.Client(
            api_key=settings.gemini_api_key.get_secret_value(),
            http_options=types.HttpOptions(
                timeout=settings.llm_timeout_seconds * 1000
            ),
        ) as client:

            batch_size = settings.embedding_batch_size

            for start in range(0, len(texts), batch_size):

                batch = texts[start:start + batch_size]

                response = client.models.embed_content(
                    model=settings.embedding_model,
                    contents=batch,
                    config=types.EmbedContentConfig(
                        task_type=task_type,
                        output_dimensionality=(
                            settings.embedding_dimension
                        ),
                    ),
                )

                embeddings = response.embeddings or []

                if len(embeddings) != len(batch):
                    raise RuntimeError(
                        "Embedding count mismatch"
                    )

                for embedding in embeddings:

                    vector = embedding.values or []

                    if len(vector) != settings.embedding_dimension:
                        raise RuntimeError(
                            "Invalid embedding dimensions"
                        )

                    if not all(isfinite(v) for v in vector):
                        raise RuntimeError(
                            "Embedding contains invalid values"
                        )

                    if not any(vector):
                        raise RuntimeError("Zero embedding vector")

                    vectors.append(vector)

        return vectors

    def embed_documents(
        self,
        texts: list[str],
    ) -> list[list[float]]:

        return self._embed(
            texts,
            task_type="RETRIEVAL_DOCUMENT",
        )

    def embed_query(
        self,
        query: str,
    ) -> list[float]:

        return self._embed(
            [query],
            task_type="RETRIEVAL_QUERY",
        )[0]


embedding_service = EmbeddingService()
