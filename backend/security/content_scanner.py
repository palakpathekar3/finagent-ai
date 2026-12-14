from backend.agents.nodes.safety_agent import evaluate_safety


def contains_restricted_content(value: object) -> bool:
    """Inspect nested generated content for restricted text."""

    if isinstance(value, str):
        return not evaluate_safety(value).is_safe

    if isinstance(value, dict):
        return any(
            contains_restricted_content(item)
            for item in value.values()
        )

    if isinstance(value, (list, tuple)):
        return any(
            contains_restricted_content(item)
            for item in value
        )

    return False
