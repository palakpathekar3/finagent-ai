import pytest

from backend.rag.citations import extract_citation_ids


@pytest.mark.parametrize(
    ("answer", "expected"),
    [
        ("Identity proof [S1]", ["S1"]),
        ("Documents [S1, S2]", ["S1", "S2"]),
        ("Process [S4, S5]", ["S4", "S5"]),
        ("[S1] [S2] [S1]", ["S1", "S2"]),
        ("[S1,S2,S3]", ["S1", "S2", "S3"]),
        ("No citations available", []),
        ("Unknown source [S99]", ["S99"]),
        ("[S2, S1] [S3]", ["S2", "S1", "S3"]),
    ],
)
def test_extract_citation_ids(answer, expected):

    assert extract_citation_ids(answer) == expected
