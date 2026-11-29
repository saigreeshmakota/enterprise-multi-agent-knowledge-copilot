
from rag.retriever import DocumentRetriever


def test_it_password_policy_retrieval():

    retriever = DocumentRetriever()

    results = retriever.retrieve(
        "How can an employee reset their password?"
    )

    assert len(results) > 0

    assert results[0]["source"] == "it_support_policy.txt"

    assert results[0]["page"] == 1

    assert "contact the it support team" in results[0]["content"].lower()


def test_it_support_hours_retrieval():

    retriever = DocumentRetriever()

    results = retriever.retrieve(
        "What are the IT support hours?"
    )

    assert len(results) > 0

    assert results[0]["source"] == "it_support_policy.txt"

    assert "9 am to 6 pm" in results[0]["content"].lower()


def test_unsupported_question_returns_no_results():

    retriever = DocumentRetriever()

    results = retriever.retrieve(
        "What is the company cafeteria menu?"
    )

    assert results == []
