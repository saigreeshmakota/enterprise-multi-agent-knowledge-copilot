
import uuid
import pytest
import backend.first_agent as first_agent


@pytest.mark.parametrize(
    "category, employee_request, expected_agent",
    [
        (
            "IT",
            "My laptop is not connecting to Wi-Fi.",
            "IT Support Agent"
        ),
        (
            "HR",
            "I want to apply for annual leave.",
            "HR Support Agent"
        ),
        (
            "FINANCE",
            "I have a question about my salary.",
            "Finance Support Agent"
        ),
        (
            "SECURITY",
            "I received a suspicious email.",
            "Security Support Agent"
        ),
        (
            "GENERAL",
            "Explain the work-from-home policy.",
            "General Support Agent"
        ),
    ],
)
def test_complete_workflow(
    monkeypatch,
    category,
    employee_request,
    expected_agent
):

    def mock_model_response(prompt):

        if "classify the CURRENT employee request" in prompt:
            return category

        if f"You are the {expected_agent}" in prompt:
            return f"{expected_agent} successfully handled the request."

        return "Unexpected prompt received."

    monkeypatch.setattr(
        first_agent,
        "get_model_response",
        mock_model_response
    )

    result = first_agent.support_graph.invoke(
        {
            "employee_requests": employee_request,
            "chat_history": []
        },
        config={
            "configurable": {
                "thread_id": f"test_{category.lower()}_{uuid.uuid4()}"
            }
        }
    )

    assert result["request_category"] == category
    assert expected_agent in result["agent_response"]
    assert len(result["chat_history"]) == 2
