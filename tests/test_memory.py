
import backend.first_agent as first_agent


def test_conversation_memory_retains_previous_messages(monkeypatch):

    captured_prompts = []

    def mock_model_response(prompt):
        captured_prompts.append(prompt)

        if "classify the CURRENT employee request" in prompt:
            return "IT"

        return "Mock IT support response."

    monkeypatch.setattr(
        first_agent,
        "get_model_response",
        mock_model_response
    )

    config = {
        "configurable": {
            "thread_id": "memory_test_employee_001"
        }
    }

    # First employee message
    first_agent.support_graph.invoke(
        {
            "employee_requests": "My name is Rahul and I need Wi-Fi support."
        },
        config=config
    )

    # Second employee message in the same conversation
    first_agent.support_graph.invoke(
        {
            "employee_requests": "What is my name?"
        },
        config=config
    )

    # Find the Supervisor's second prompt
    supervisor_prompts = [
        prompt for prompt in captured_prompts
        if "classify the CURRENT employee request" in prompt
    ]

    assert len(supervisor_prompts) == 2
    assert "Rahul" in supervisor_prompts[1]


def test_conversations_are_isolated_between_employees(monkeypatch):

    captured_prompts = []

    def mock_model_response(prompt):
        captured_prompts.append(prompt)

        if "classify the CURRENT employee request" in prompt:
            return "IT"

        return "Mock IT support response."

    monkeypatch.setattr(
        first_agent,
        "get_model_response",
        mock_model_response
    )

    employee_one_config = {
        "configurable": {
            "thread_id": "isolation_employee_001"
        }
    }

    employee_two_config = {
        "configurable": {
            "thread_id": "isolation_employee_002"
        }
    }

    # Employee 1 shares personal information
    first_agent.support_graph.invoke(
        {
            "employee_requests": "My name is Rahul."
        },
        config=employee_one_config
    )

    # Employee 2 starts a separate conversation
    first_agent.support_graph.invoke(
        {
            "employee_requests": "My name is Priya."
        },
        config=employee_two_config
    )

    # Get the Supervisor prompt for employee 2
    supervisor_prompts = [
        prompt for prompt in captured_prompts
        if "classify the CURRENT employee request" in prompt
    ]

    employee_two_prompt = supervisor_prompts[-1]

    assert "Priya" in employee_two_prompt
    assert "Rahul" not in employee_two_prompt
