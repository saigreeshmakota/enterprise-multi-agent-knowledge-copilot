
import os
import operator 
from typing import TypedDict , Annotated
from langgraph.checkpoint.memory import InMemorySaver
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, START, END


# 1. Load environment variables
load_dotenv()

if not os.getenv("GOOGLE_API_KEY"):
    raise ValueError("GOOGLE_API_KEY not found in .env")


# 2. Initialize Gemini
llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    max_retries=2,
    timeout=60
)


# 3. Define shared LangGraph state
class SupportState(TypedDict):
    employee_requests: str
    request_category: str
    agent_response: str

    chat_history: Annotated[list[str], operator.add]  # For storing conversation history


# 4. Helper function to extract Gemini response
def extract_text(content):
    if isinstance(content, list):
        return "\n".join(
            block["text"]
            for block in content
            if isinstance(block, dict)
            and block.get("type") == "text"
        )

    return str(content)


# 5. Supervisor Agent
def supervisor_agent(state: SupportState):

    employee_request = state["employee_requests"]

    history = "\n".join(state.get("chat_history", []))

    prompt = f"""
    You are the Supervisor Agent of an enterprise
    customer support system.

    Previous conversation:
    {history}

    Analyze the employee request and classify it
    into exactly ONE of these categories:

    IT - Laptop, computer, software, network,
         technical issues and login problems.

    HR - Leave, attendance, employee policies
         and onboarding.

    FINANCE - Payroll errors, salary payments,
              reimbursements and financial queries.

    SECURITY - Phishing, suspicious emails,
               unauthorized access and security incidents.

    GENERAL - Requests that do not fit the above categories.

    Return ONLY the category name.
    Use previous conversation context when needed.

    Employee request:
    {employee_request}
    """

    response = llm.invoke(prompt)

    category = extract_text(response.content).strip().upper()

    # Validate the category
    valid_categories = {
        "IT", "HR", "FINANCE", "SECURITY", "GENERAL"
    }

    if category not in valid_categories:
        category = "GENERAL"

    print("\nSupervisor Agent classified the request:", category)

    return {
        "request_category": category
    }


# 6. Reusable Gemini Specialist Response Function

def generate_specialist_response(state: SupportState,role :str ,instructions :str):

    print(f"\n{role} activated")

    employee_request = state["employee_requests"]

    history = "\n".join(state.get("chat_history", []))

    prompt = f"""
    You are the {role} in an enterprise customer support system.

    Your responsibilities:
    {instructions}

    Previous conversation:
    {history}

    Latest employee request:
    {employee_request}

    Instructions:
    1. Understand the employee's problem.
    2. Remember previous interactions.
    3. Avoid repeating troubleshooting steps already completed.
    4. Provide practical and professional guidance.
    5. Ask questions if more information is required.
    """

    response = llm.invoke(prompt)

    answer = extract_text(response.content).strip()


    return {
    "agent_response": answer,
    "chat_history": [
        f"Employee: {employee_request}",
        f"{role}: {answer}"
    ]
}   

# IT Specialist
def it_support_agent(state: SupportState):

   

    return generate_specialist_response(
        state,
        "IT Support Agent",
        "Handle laptop, computer, software, network and login issues."
    )


# HR Specialist
def hr_support_agent(state: SupportState):

    print("\nHR Agent activated")

    return generate_specialist_response(
        state,
        "HR Support Agent",
        "Handle leave, attendance, onboarding and employee policy questions."
    )


# Finance Specialist
def finance_support_agent(state: SupportState):

    print("\nFinance Agent activated")

    return generate_specialist_response(
        state,
        "Finance Support Agent",
        "Handle payroll, salary payments and reimbursement questions."
    )


# Security Specialist
def security_support_agent(state: SupportState):

    print("\nSecurity Agent activated")

    return generate_specialist_response(
        state,
        "Security Support Agent",
        "Handle phishing, suspicious emails and unauthorized access incidents."
    )


# General Specialist
def general_support_agent(state: SupportState):

    print("\nGeneral Support Agent activated")

    return generate_specialist_response(
        state,
        "General Support Agent",
        "Handle general employee questions and requests."
    )



# 7. Conditional Routing Function

def route_request(state: SupportState):

    category = state["request_category"]

    return category


# 8. Build LangGraph Workflow

graph_builder = StateGraph(SupportState)


# Register all nodes
graph_builder.add_node("supervisor", supervisor_agent)

graph_builder.add_node("it_support", it_support_agent)
graph_builder.add_node("hr_support", hr_support_agent)
graph_builder.add_node("finance_support", finance_support_agent)
graph_builder.add_node("security_support", security_support_agent)
graph_builder.add_node("general_support", general_support_agent)


# Define starting point
graph_builder.add_edge(START, "supervisor")


# Define conditional routing
graph_builder.add_conditional_edges(
    "supervisor",
    route_request,
    {
        "IT": "it_support",
        "HR": "hr_support",
        "FINANCE": "finance_support",
        "SECURITY": "security_support",
        "GENERAL": "general_support"
    }
)


# Connect specialist agents to END
graph_builder.add_edge("it_support", END)
graph_builder.add_edge("hr_support", END)
graph_builder.add_edge("finance_support", END)
graph_builder.add_edge("security_support", END)
graph_builder.add_edge("general_support", END)


# 9. Compile Graph
memory = InMemorySaver()

support_graph = graph_builder.compile(
    checkpointer=memory
)


# 10. Execute Workflow
if __name__ == "__main__":

    config = {
        "configurable": {
            "thread_id": "employee_101"
        }
    }

    print("\nEnterprise Multi-Agent Support System")
    print("Type 'exit' to stop the conversation.")

    while True:

        employee_request = input("\nEmployee: ")

        if employee_request.lower() == "exit":
            print("Conversation ended.")
            break

        result = support_graph.invoke(
            {
                "employee_requests": employee_request
            },
            config=config
        )

        print("\nCategory:", result["request_category"])

        print("\nAI Support Agent:")
        print(result["agent_response"])