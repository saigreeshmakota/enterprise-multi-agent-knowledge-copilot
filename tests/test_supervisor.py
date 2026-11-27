import pytest
import backend.first_agent as first_agent


@pytest.mark.parametrize(
    "model_output, expected_category",
    [
        ("IT", "IT"),
        ("HR", "HR"),
        ("FINANCE", "FINANCE"),
        ("SECURITY", "SECURITY"),
        ("GENERAL", "GENERAL"),
    ],
)
def test_supervisor_valid_categories(
    monkeypatch, model_output, expected_category
):
    # Replace the real AI model with a controlled response
    monkeypatch.setattr(
        first_agent,
        "get_model_response",
        lambda prompt: model_output
    )

    state = {
        "employee_requests": "Test employee request",
        "chat_history": [],
    }

    result = first_agent.supervisor_agent(state)

    assert result["request_category"] == expected_category


def test_supervisor_invalid_category_defaults_to_general(monkeypatch):
    # Simulate an unexpected AI response
    monkeypatch.setattr(
        first_agent,
        "get_model_response",
        lambda prompt: "UNKNOWN"
    )

    state = {
        "employee_requests": "Test employee request",
        "chat_history": [],
    }

    result = first_agent.supervisor_agent(state)

    assert result["request_category"] == "GENERAL"