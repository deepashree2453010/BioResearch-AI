import pytest
from security.input_validator import validate_question, InputValidationError

def test_question_trimmed():
    assert validate_question("  What is RAG?  ") == "What is RAG?"

def test_empty_question_rejected():
    with pytest.raises(InputValidationError):
        validate_question("   ")

def test_long_question_rejected():
    with pytest.raises(InputValidationError):
        validate_question("a" * 2001)
