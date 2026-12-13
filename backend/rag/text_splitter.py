from hashlib import sha256

from langchain_core.documents import Document
from langchain_text_splitters import (
    RecursiveCharacterTextSplitter,
)


def split_documents(
    documents: list[Document],
    chunk_size: int = 500,
    chunk_overlap: int = 100,
) -> list[Document]:

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive")

    if not 0 <= chunk_overlap < chunk_size:
        raise ValueError("Invalid chunk overlap")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""],
        add_start_index=True,
    )

    chunks = splitter.split_documents(documents)

    for index, chunk in enumerate(chunks):
        source = chunk.metadata.get("source", "unknown")
        page = chunk.metadata.get("page", 0)
        start = chunk.metadata.get("start_index", 0)

        identity = (
            f"{source}:{page}:{start}:"
            f"{chunk.page_content}"
        )

        chunk.metadata["chunk_id"] = sha256(
            identity.encode("utf-8")
        ).hexdigest()

        chunk.metadata["chunk_index"] = index
        chunk.metadata["character_count"] = len(
            chunk.page_content
        )

    return chunks
