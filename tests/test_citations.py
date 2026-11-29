
import backend.first_agent as first_agent


def test_it_agent_attaches_actual_document_citation(monkeypatch):

    class FakeRetriever:

        def retrieve(self, question, top_k=2):
            return [
                {
                    "content": "IT support is available from 9 AM to 6 PM.",
                    "source": "it_support_policy.txt",
                    "page": None,
                    "metadata": {"source": "it_support_policy.txt"},
                    "distance": 0.42
                }
            ]

    monkeypatch.setattr(
        first_agent,
        "DocumentRetriever",
        FakeRetriever
    )

    monkeypatch.setattr(
        first_agent,
        "get_model_response",
        lambda prompt: "IT support is available from 9 AM to 6 PM."
    )

    result = first_agent.generate_specialist_response(
        {
            "employee_requests": "What are the IT support hours?",
            "chat_history": []
        },
        "IT Support Agent",
        "Handle IT support questions."
    )

    assert "Sources: it_support_policy.txt" in result["agent_response"]


def test_hr_agent_attaches_source_and_page(monkeypatch):

    class FakeRetriever:

        def retrieve(self, question, top_k=2):
            return [
                {
                    "content": "Annual leave: 12 days per year.",
                    "source": "hr_policy.pdf",
                    "page": 1,
                    "metadata": {
                        "source": "hr_policy.pdf",
                        "page": 1
                    },
                    "distance": 0.40
                }
            ]

    monkeypatch.setattr(
        first_agent,
        "DocumentRetriever",
        FakeRetriever
    )

    monkeypatch.setattr(
        first_agent,
        "get_model_response",
        lambda prompt: "Employees receive 12 annual leave days."
    )

    result = first_agent.generate_specialist_response(
        {
            "employee_requests": "How many annual leave days are available?",
            "chat_history": []
        },
        "HR Support Agent",
        "Handle HR policy questions."
    )

    assert "Sources: hr_policy.pdf, Page 1" in result["agent_response"]


def test_no_citation_when_no_documents_are_retrieved(monkeypatch):

    class FakeRetriever:

        def retrieve(self, question, top_k=2):
            return []

    monkeypatch.setattr(
        first_agent,
        "DocumentRetriever",
        FakeRetriever
    )

    monkeypatch.setattr(
        first_agent,
        "get_model_response",
        lambda prompt: "This information is not available in the provided documents."
    )

    result = first_agent.generate_specialist_response(
        {
            "employee_requests": "What is the company holiday party theme?",
            "chat_history": []
        },
        "HR Support Agent",
        "Handle HR policy questions."
    )

    assert "Sources:" not in result["agent_response"]
