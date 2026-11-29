
import os
import operator 
from typing import TypedDict , Annotated
from urllib import response
from langgraph.checkpoint.postgres import PostgresSaver
from psycopg_pool import ConnectionPool
from dotenv import load_dotenv
from backend.model_fallback import get_model_response
from rag.retriever import DocumentRetriever
from langgraph.graph import StateGraph, START, END


# Load environment variables
load_dotenv()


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
    You are an intelligent Supervisor Agent
    in an enterprise multi-agent support system.

    Your task is to classify the CURRENT employee request
    into exactly ONE category.

    CATEGORIES:

    IT:
    Laptop, desktop, hardware, software, network,
    Wi-Fi, VPN, technical problems and login issues.

    HR:
    Leave applications, attendance, onboarding,
    employee records, benefits and HR requests
    remote work, work-from-home policies,
    working hours and HR requests.

    FINANCE:
    Salary, payroll, payslips, tax deductions,
    reimbursements and financial queries.

    SECURITY:
    Phishing emails, suspicious links, malware,
    unauthorized access, password theft and security incidents.

    GENERAL:
     General company information, greetings,
    introductions and questions that do not belong
    to IT, HR, FINANCE or SECURITY.

    CLASSIFICATION RULES:

    1. Always prioritize the CURRENT employee request.
    2. Do not classify a request based only on previous topics.
    3. Use conversation history only when the current request
       refers to earlier information.
    4. Personal introductions without a specific HR request
       belong to GENERAL.
    5. Questions asking for previously shared personal details
       belong to GENERAL.
    6. Remote work, work-from-home, workplace policy
    and employee policy questions belong to HR.
    7. Leave and attendance requests belong to HR.
    8. Return exactly one category name.
    9. Never provide explanations or additional text.

    PREVIOUS CONVERSATION:
    {history}

    CURRENT EMPLOYEE REQUEST:
    {employee_request}

    Return only:
    IT, HR, FINANCE, SECURITY, or GENERAL.
    """

    response = get_model_response(prompt)

    category = response.strip().upper()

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


def generate_specialist_response(state: SupportState, role: str, instructions: str):

    print(f"\n{role} activated")

    employee_request = state["employee_requests"]
    history = "\n".join(state.get("chat_history", []))

    context = ""
    retrieved_documents = []

    # Retrieve company documents for HR and IT requests
    if role in ["HR Support Agent", "IT Support Agent"]:

        retriever = DocumentRetriever()

        retrieved_documents = retriever.retrieve(
            employee_request,
            top_k=2
        )

        context = "\n\n".join(
            f"Document Content:\n{document['content']}\n"
            f"Source: {document['source']}, "
            f"Page: {document['page']}"
            for document in retrieved_documents
        )

    # Generate citations directly from retrieved metadata
    citations = []

    for document in retrieved_documents:

        source = document.get("source", "unknown")
        page = document.get("page")

        if page is not None:
            citation = f"{source}, Page {page}"
        else:
            citation = source

        if citation not in citations:
            citations.append(citation)

    prompt = f"""
You are the {role} in an enterprise customer support system.

Your responsibilities:
{instructions}

Previous conversation:
{history}

Relevant company documents:
{context if context else "No relevant company documents were found."}

Latest employee request:
{employee_request}

Instructions:
1. Understand the employee's problem.
2. Remember previous interactions.
3. Avoid repeating troubleshooting steps already completed.
4. Provide practical and professional guidance.
5. Ask questions if more information is required.
6. For HR and IT policy questions, use the relevant company documents provided.
7. Do not invent company policies or benefits.
8. If the documents do not contain the requested policy information,
   clearly say it is unavailable in the provided company documents.
9. Do not create, guess, or invent document citations.
10. Only use the retrieved document content as evidence for company policies.
11. If no relevant documents are found, do not claim that a policy
    or company-specific fact has been verified.
12. You may still provide general troubleshooting guidance where appropriate,
    but distinguish it from official company policy.

Do not generate a Sources section. The application will attach citations.
"""

    answer = get_model_response(prompt)

    # Attach verified citations from retrieved document metadata
    if citations:
        answer = (
            f"{answer.rstrip()}\n\n"
            f"Sources: {'; '.join(citations)}"
        )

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
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL is not configured in .env")

connection_pool = ConnectionPool(
    conninfo=DATABASE_URL,
    min_size=1,
    max_size=5,
    kwargs={
        "autocommit": True,
        "prepare_threshold": 0
    },
    open=True
)

memory = PostgresSaver(connection_pool)
memory.setup()

support_graph = graph_builder.compile(checkpointer=memory)

import atexit

atexit.register(connection_pool.close)


# 10. Execute Workflow

# 10. Execute Workflow
if __name__ == "__main__":

    print("\nEnterprise Multi-Agent Support System")

    employee_id = input("\nEnter your Employee ID: ").strip()

    if not employee_id:
        raise ValueError("Employee ID cannot be empty.")

    config = {
        "configurable": {
            "thread_id": employee_id
        }
    }

    print(f"\nWelcome, {employee_id}!")
    print("Type 'exit' to stop the conversation.")

    while True:

        employee_request = input("\nEmployee: ")

        if employee_request.lower().strip() == "exit":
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
