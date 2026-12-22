import re

class InputValidationError(ValueError):
    pass

def validate_question(question: str, max_chars: int = 2000) -> str:
    if not isinstance(question, str):
        raise InputValidationError("Question must be text.")
    question = question.strip()
    if not question:
        raise InputValidationError("Enter a research question.")
    if len(question) > max_chars:
        raise InputValidationError(f"Question must be {max_chars} characters or fewer.")
    if not re.search(r"[A-Za-z0-9]", question):
        raise InputValidationError("Enter a meaningful research question.")
    return question
