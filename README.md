# Enterprise Multi-Agent Knowledge Copilot

An AI-powered enterprise support assistant that uses multiple specialized AI agents to understand employee requests, identify their categories, and generate relevant responses.

**Project Status:** Early Development – Multi-Agent Prototype Implemented

---

## 1. Problem Statement

In many organizations, employees regularly need assistance with IT issues, HR policies, finance-related queries, security concerns, and general workplace questions.

Traditionally, employees depend on different support teams or manually search through internal resources to find answers.

This creates several challenges:

- Employees may not know which department handles their request.
- Support teams receive repetitive and frequently asked questions.
- Requests can be routed to the wrong department.
- Finding relevant information across different resources takes time.
- A single general-purpose chatbot may not handle different business domains effectively.

As organizations grow, managing these requests efficiently becomes increasingly difficult.

## 2. Proposed Solution

The Enterprise Multi-Agent Knowledge Copilot aims to simplify internal employee support through a multi-agent AI architecture.

Instead of relying on one general-purpose AI agent, the system uses a Supervisor Agent that analyzes incoming employee requests and routes them to specialized agents.

Each specialized agent is responsible for a particular business domain.

The system is designed to:

- Understand employee requests using an LLM.
- Classify requests into appropriate categories.
- Route requests to specialized AI agents.
- Generate context-aware responses.
- Maintain conversational context.
- Support multiple model providers through an automatic fallback mechanism.
- Evolve into an enterprise knowledge assistant capable of retrieving information from internal documents.

## 3. How the System Works

The planned workflow is:

1. An employee submits a request.
2. The Supervisor Agent analyzes the request.
3. The request is classified into a category.
4. The corresponding specialized agent is activated.
5. The specialized agent generates a response.
6. The response is returned to the employee.

### Multi-Agent Architecture

```text
             Employee Request
                    |
                    v
             Supervisor Agent
                    |
             Request Classification
                    |
       +------------+------------+
       |            |            |
       v            v            v
   IT Support    HR Support   Finance Support
     Agent         Agent         Agent
       |            |            |
       +------------+------------+
                    |
          +---------+---------+
          |                   |
          v                   v
    Security Agent       General Agent
          |                   |
          +---------+---------+
                    |
                    v
             Final Response
```

## 4. Specialized AI Agents

| Agent | Responsibility |
|---|---|
| Supervisor Agent | Understands and classifies employee requests |
| IT Support Agent | Handles technical and IT-related queries |
| HR Support Agent | Handles employee and HR-related questions |
| Finance Support Agent | Handles finance-related requests |
| Security Agent | Handles security-related concerns |
| General Support Agent | Handles general workplace queries |

## 5. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| LangGraph | Multi-agent workflow orchestration |
| LangChain | LLM integration |
| Google Gemini API | Primary LLM integration |
| Groq API | Planned cloud-model fallback |
| Ollama | Planned local-model fallback |
| FastAPI | Planned backend API |
| Pydantic | Data validation and settings |
| Python-dotenv | Environment variable management |
| Pytest | Planned automated testing |

## 6. Model Fallback Strategy

One of the planned capabilities is automatic LLM provider fallback.

API providers may become temporarily unavailable because of rate limits, service errors, or model availability issues.

To improve reliability, the project will use a provider fallback strategy:

```text
             Employee Request
                    |
                    v
              Gemini API
                    |
             Request Successful?
                /       \
              Yes        No
               |          |
               v          v
            Response    Groq API
                           |
                    Request Successful?
                       /       \
                     Yes        No
                      |          |
                      v          v
                   Response   Ollama
                                 |
                                 v
                              Response
```

**Planned provider order:**

1. Google Gemini – Primary provider.
2. Groq – Secondary cloud provider.
3. Ollama – Local fallback provider.

All external providers will be configured using their available free-tier access. Actual model availability and quotas will be verified before integration.

## 7. Current Development Status

The project is currently in its early development stage.

### Implemented in the codebase

- Initial LangGraph workflow structure.
- Supervisor Agent implementation.
- Request classification into IT, HR, Finance, Security and General categories.
- Five specialized agent implementations.
- Conditional routing from the Supervisor Agent.
- Response generation through Gemini integration.
- In-memory conversation checkpointing using LangGraph.

### Currently working on

- Configuring multiple free-tier LLM providers.
- Building an automatic model fallback mechanism.
- Improving error handling and response reliability.
- Creating a dedicated automated test suite.
- Improving project documentation.

### Not yet implemented

- Automatic Gemini-to-Groq-to-Ollama fallback.
- Dedicated automated test coverage.
- FastAPI endpoints for application access.
- Enterprise document ingestion and retrieval (RAG).
- Persistent conversation and user storage.
- Production deployment and monitoring.

## 8. Project Structure

```text
enterprise-multi-agent-knowledge-copilot/
│
├── backend/
│   ├── __init__.py
│   └── first_agent.py
│
├── requirements.txt
├── test_gemini.py
├── .gitignore
└── README.md
```

### Important Files

- `backend/first_agent.py` – Contains the initial multi-agent workflow, Supervisor Agent, specialized agents and LangGraph configuration.
- `test_gemini.py` – Standalone Gemini API connectivity check.
- `requirements.txt` – Python project dependencies.
- `.gitignore` – Excludes environment files, virtual environments and generated files.
- `README.md` – Project documentation.

## 9. Setup and Installation

### Step 1: Clone the repository

```bash
git clone https://github.com/saigreeshmakota/enterprise-multi-agent-knowledge-copilot.git

cd enterprise-multi-agent-knowledge-copilot
```

### Step 2: Create a virtual environment

```bash
python3 -m venv venv

source venv/bin/activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure environment variables

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_gemini_api_key
GROQ_API_KEY=your_groq_api_key
```

Add provider keys only when those integrations are configured. Never commit `.env` to GitHub.

### Step 5: Run the current prototype

```bash
python backend/first_agent.py
```

The current prototype is designed to accept employee requests through the terminal and route them through the multi-agent workflow.

## 10. Testing Strategy

Automated testing is planned as part of the reliability improvements.

The intended test coverage includes:

- Supervisor classification tests.
- Correct agent routing tests.
- Specialized agent response tests.
- Invalid category handling.
- Model provider fallback tests.
- API rate-limit and timeout handling.
- Conversation state and memory tests.

The standalone Gemini connectivity script is not a substitute for a dedicated automated test suite.

## 11. Development Roadmap

| Phase | Planned Work | Status |
|---|---|---|
| Phase 1 | Initial multi-agent architecture | Implemented in code |
| Phase 2 | Gemini integration | Implemented in code |
| Phase 3 | Multiple free-tier model integration | In progress |
| Phase 4 | Automatic model fallback | Planned |
| Phase 5 | Automated testing and validation | Planned |
| Phase 6 | FastAPI backend | Planned |
| Phase 7 | Enterprise document ingestion and RAG | Planned |
| Phase 8 | Persistent memory and multi-user support | Planned |
| Phase 9 | Deployment, monitoring and production readiness | Planned |

## 12. Project Objective

The long-term objective is to develop a reliable, scalable and modular enterprise AI assistant that combines multi-agent orchestration, knowledge retrieval, model-provider fallback and automated evaluation.

The project focuses on practical AI engineering concepts such as:

- Agent orchestration.
- LLM integration.
- Intelligent request routing.
- Context management.
- Model reliability and fallback.
- Backend API development.
- Retrieval-Augmented Generation (RAG).
- Automated testing and evaluation.

---

**Author:** Sai Greeshma Kota

