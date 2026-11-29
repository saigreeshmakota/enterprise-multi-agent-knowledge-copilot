
import backend.first_agent as first_agent


def test_it_agent_receives_document_grounding_instructions(monkeypatch):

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

    captured_prompt = {}

    def mock_model_response(prompt):
        captured_prompt["value"] = prompt
        return "IT support is available from 9 AM to 6 PM."

    monkeypatch.setattr(
        first_agent,
        "DocumentRetriever",
        FakeRetriever
    )

    monkeypatch.setattr(
        first_agent,
        "get_model_response",
        mock_model_response
    )

    first_agent.generate_specialist_response(
        {
            "employee_requests": "What are the IT support hours?",
            "chat_history": []
        },
        "IT Support Agent",
        "Handle IT support questions."
    )

    prompt = captured_prompt["value"]

    assert "IT support is available from 9 AM to 6 PM." in prompt
    assert "it_support_policy.txt" in prompt
    assert "Do not invent company policies" in prompt
    assert "only use the retrieved document content" in prompt.lower()


def test_hr_agent_is_told_when_no_documents_are_available(monkeypatch):

    class FakeRetriever:

        def retrieve(self, question, top_k=2):
            return []

    captured_prompt = {}

    def mock_model_response(prompt):
        captured_prompt["value"] = prompt
        return "This information is not available in the provided documents."

    monkeypatch.setattr(
        first_agent,
        "DocumentRetriever",
        FakeRetriever
    )

    monkeypatch.setattr(
        first_agent,
        "get_model_response",
        mock_model_response
    )

    first_agent.generate_specialist_response(
        {
            "employee_requests": "Does the company provide 30 days of annual leave?",
            "chat_history": []
        },
        "HR Support Agent",
        "Handle HR policy questions."
    )

    prompt = captured_prompt["value"]

    assert "No relevant company documents were found." in prompt
    assert "Do not invent company policies" in prompt
    assert "unavailable in the provided company documents" in prompt.lower()
