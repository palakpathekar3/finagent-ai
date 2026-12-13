from pydantic import BaseModel, Field


class DocumentInfo(BaseModel):
    filename: str
    file_type: str
    size_bytes: int = Field(ge=0)
    word_count: int = Field(ge=0)
    chunk_count: int = Field(ge=0)
    indexed_chunks: int = Field(ge=0)


class KnowledgeBaseStats(BaseModel):
    total_documents: int = Field(ge=0)
    total_chunks: int = Field(ge=0)
    indexed_vectors: int = Field(ge=0)
    embedding_dimension: int = Field(gt=0)
    embedding_model: str
    collection_name: str
    database_status: str
    distance_metric: str
    storage_bytes: int = Field(ge=0)


class DocumentCatalogue(BaseModel):
    stats: KnowledgeBaseStats
    documents: list[DocumentInfo]
