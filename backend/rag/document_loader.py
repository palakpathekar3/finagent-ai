from pathlib import Path

from langchain_core.documents import Document
from pypdf import PdfReader

BASE_DIR = Path(__file__).resolve().parents[2]
KNOWLEDGE_DIR = BASE_DIR / "data" / "knowledge_base"

SUPPORTED_EXTENSIONS = {".md", ".txt", ".pdf"}
MAX_FILE_SIZE = 10 * 1024 * 1024


def load_document(file_path: Path) -> list[Document]:
    file_path = Path(file_path)

    if not file_path.is_file():
        raise FileNotFoundError(file_path)

    extension = file_path.suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file type: {extension}"
        )

    if file_path.stat().st_size > MAX_FILE_SIZE:
        raise ValueError("Document exceeds 10 MB limit")

    metadata = {
        "source": file_path.name,
        "file_type": extension.lstrip("."),
    }

    if extension == ".pdf":
        reader = PdfReader(file_path)
        documents = []

        for page_number, page in enumerate(
            reader.pages, start=1
        ):
            text = (page.extract_text() or "").strip()

            if text:
                documents.append(
                    Document(
                        page_content=text,
                        metadata={
                            **metadata,
                            "page": page_number,
                        },
                    )
                )

        return documents

    text = file_path.read_text(
        encoding="utf-8"
    ).strip()

    if not text:
        return []

    return [
        Document(
            page_content=text,
            metadata=metadata,
        )
    ]


def load_knowledge_base(
    directory: Path = KNOWLEDGE_DIR,
) -> list[Document]:

    directory = Path(directory)

    if not directory.is_dir():
        raise FileNotFoundError(directory)

    documents = []

    for path in sorted(directory.iterdir()):
        if (
            path.is_file()
            and path.suffix.lower() in SUPPORTED_EXTENSIONS
        ):
            documents.extend(load_document(path))

    return documents
