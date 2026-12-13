import re


def extract_citation_ids(answer: str) -> list[str]:

    groups = re.findall(
        r"\[(S\d+(?:\s*,\s*S\d+)*)\]",
        answer,
    )

    citation_ids = []

    for group in groups:

        for citation_id in re.findall(
            r"S\d+", group
        ):

            if citation_id not in citation_ids:
                citation_ids.append(citation_id)

    return citation_ids
