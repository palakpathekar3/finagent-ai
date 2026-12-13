import json
from time import perf_counter
from uuid import uuid4

from google import genai
from google.genai import types

from backend.core.config import settings
from backend.models.assistant import (
    AssistantRequest,
    AssistantResponse,
    SourceCitation,
)
from backend.prompts.rag_prompt import RAG_SYSTEM_PROMPT
from backend.rag.citations import extract_citation_ids
from backend.rag.retriever import semantic_retriever


class RAGPipeline:

    def generate_response(
        self,
        request: AssistantRequest,
    ) -> AssistantResponse:

        if not settings.gemini_api_key:
            raise RuntimeError("Gemini API key is missing")

        start_time = perf_counter()

        retrieval_start = perf_counter()

        chunks = semantic_retriever.retrieve(
            query=request.message
        )

        retrieval_latency = round(
            (perf_counter() - retrieval_start) * 1000,
            2,
        )

        session_id = request.session_id or uuid4()

        if not chunks:
            return AssistantResponse(
                session_id=session_id,
                answer=(
                    "The available knowledge base does not "
                    "contain enough information to answer "
                    "your question. Please contact a "
                    "qualified financial representative."
                ),
                model=settings.llm_model,
                provider=settings.llm_provider,
                rag_enabled=True,
                retrieval_latency_ms=retrieval_latency,
                latency_ms=round(
                    (perf_counter() - start_time) * 1000,
                    2,
                ),
            )

        context = []
        available_sources = {}

        for index, chunk in enumerate(chunks, start=1):

            citation_id = f"S{index}"

            context.append({
                "citation_id": citation_id,
                "source": chunk.source,
                "content": chunk.content,
            })

            available_sources[citation_id] = SourceCitation(
                citation_id=citation_id,
                source=chunk.source,
                chunk_id=chunk.chunk_id,
                score=chunk.score,
                page=chunk.page,
            )

        prompt = json.dumps(
            {
                "retrieved_context": context,
                "customer_question": request.message,
            },
            ensure_ascii=False,
        )

        with genai.Client(
            api_key=settings.gemini_api_key.get_secret_value(),
            http_options=types.HttpOptions(
                timeout=settings.llm_timeout_seconds * 1000
            ),
        ) as client:

            response = client.models.generate_content(
                model=settings.llm_model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=RAG_SYSTEM_PROMPT,
                    temperature=settings.llm_temperature,
                    max_output_tokens=(
                        settings.llm_max_output_tokens
                    ),
                ),
            )

        answer = (response.text or "").strip()

        if not answer:
            raise RuntimeError("LLM returned an empty response")

        cited_ids = extract_citation_ids(answer)

        invalid_ids = [
            citation_id
            for citation_id in cited_ids
            if citation_id not in available_sources
        ]

        if invalid_ids:
            raise RuntimeError(
                "LLM generated invalid source citations"
            )

        sources = [
            available_sources[citation_id]
            for citation_id in cited_ids
        ]

        usage = response.usage_metadata

        return AssistantResponse(
            session_id=session_id,
            answer=answer,
            model=settings.llm_model,
            provider=settings.llm_provider,
            input_tokens=(
                (usage.prompt_token_count or 0)
                if usage else 0
            ),
            output_tokens=(
                (usage.candidates_token_count or 0)
                if usage else 0
            ),
            total_tokens=(
                (usage.total_token_count or 0)
                if usage else 0
            ),
            latency_ms=round(
                (perf_counter() - start_time) * 1000,
                2,
            ),
            retrieval_latency_ms=retrieval_latency,
            retrieved_chunks=len(chunks),
            sources=sources,
            rag_enabled=True,
        )


rag_pipeline = RAGPipeline()
