from backend.auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_employee,
    require_admin
)

from backend.user_store import (
    create_employee,
    get_employee
)
from fastapi import Depends
from backend.auth import get_current_employee
from fastapi import FastAPI, UploadFile, File, HTTPException
from pathlib import Path
import shutil

from rag.vector_store import VectorStore
from rag.retriever import DocumentRetriever
from pydantic import BaseModel, Field
from backend.first_agent import support_graph

class RegisterRequest(BaseModel):
    employee_id: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    employee_id: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=1, max_length=128)
# Create FastAPI application
app = FastAPI(
    title="Enterprise Knowledge Copilot API",
    description="API for managing enterprise knowledge documents",
    version="1.0.0"
)

# Document storage directory
DOCUMENT_DIR = Path("data/documents")
DOCUMENT_DIR.mkdir(parents=True, exist_ok=True)

# Maximum upload size: 10 MB
MAX_FILE_SIZE = 10 * 1024 * 1024

# Employee chat request model
class ChatRequest(BaseModel):

    employee_id: str = Field(
        min_length=1,
        max_length=5000
    )

    message: str = Field(
        min_length=1,
        max_length=5000
    )

# Root endpoint
@app.get("/")
def home():
    return {
        "message": "Enterprise Knowledge Copilot API is running",
        "status": "success"
    }


# Health check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "Enterprise Knowledge Copilot"
    }

@app.post("/auth/register")
def register_employee(request: RegisterRequest):

    employee_id = request.employee_id.strip()

    if not employee_id:
        raise HTTPException(
            status_code=400,
            detail="Employee ID cannot be empty."
        )

    try:
        hashed_password = hash_password(request.password)

        created = create_employee(
            employee_id,
            hashed_password
        )

        if not created:
            raise HTTPException(
                status_code=409,
                detail="Employee account already exists."
            )

        return {
            "message": "Employee registered successfully",
            "employee_id": employee_id,
            "status": "success"
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Employee registration failed."
        )

@app.post("/auth/login")
def login_employee(request: LoginRequest):

    employee_id = request.employee_id.strip()

    try:
        employee = get_employee(employee_id)

        if not employee or not verify_password(
            request.password,
            employee["password_hash"]
        ):
            raise HTTPException(
                status_code=401,
                detail="Invalid employee ID or password."
            )

        access_token = create_access_token(employee_id,
    employee["role"])

        return {
            "access_token": access_token,
            "token_type": "bearer",
            "employee_id": employee_id,
            "role": employee["role"],
            "status": "success"
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Login failed."
        )    
# Employee chat endpoint
@app.post("/chat")
def chat_with_agent(
    request: ChatRequest,
    employee_id: dict = Depends(get_current_employee)
):

    employee_message = request.message.strip()

    if not employee_message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty."
        )

    try:
        result = support_graph.invoke(
            {
                "employee_requests": employee_message
            },
            config={
                "configurable": {
                    "thread_id": employee_id
                }
            }
        )

        return {
            "employee_id": employee_id,
            "employee_message": employee_message,
            "request_category": result["request_category"],
            "agent_response": result["agent_response"],
            "status": "success"
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to process the employee request."
        )


# Upload PDF endpoint
@app.post("/documents/upload")
def upload_document(file: UploadFile = File(...),
                    current_admin: dict = Depends(require_admin)
                    ):
    # Validate filename
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is required."
        )

    # Validate file extension
    allowed_extensions = {".pdf", ".txt"}
    file_extension = Path(file.filename).suffix.lower()

    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and TXT files are supported."
        )

    # Validate file size
    file.file.seek(0, 2)
    file_size = file.file.tell()
    file.file.seek(0)

    if file_size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail="File size cannot exceed 10 MB."
        )

    # Create safe filename
    filename = Path(file.filename).name
    file_path = DOCUMENT_DIR / filename

    try:
        # Save uploaded PDF
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Import RAG ingestion function
        from rag.ingest import ingest_document

        # Process uploaded document
        chunk_ids = ingest_document(str(file_path))

        return {
            "message": "Document uploaded and processed successfully",
            "filename": filename,
            "chunks_stored": len(chunk_ids),
            "status": "success"
        }

    except Exception:
        # Remove incomplete file if processing fails
        if file_path.exists():
            file_path.unlink()

        raise HTTPException(
            status_code=500,
            detail="Document processing failed."
        )

    finally:
        file.file.close()


# List documents endpoint
@app.get("/documents")
def list_documents():

    documents = []

    files = sorted(
        list(DOCUMENT_DIR.glob("*.pdf"))
        + list(DOCUMENT_DIR.glob("*.txt"))
    )

    for file_path in files:
        documents.append({
            "filename": file_path.name,
            "size_bytes": file_path.stat().st_size
        })

    return {
        "total_documents": len(documents),
        "documents": documents,
        "status": "success"
    }


# Delete document endpoint
@app.delete("/documents/{filename}")
def delete_document(filename: str,
                    current_admin: dict = Depends(require_admin)
                    ):

    safe_filename = Path(filename).name

    # Reject directory paths
    if filename != safe_filename:
        raise HTTPException(
            status_code=400,
            detail="Invalid filename."
        )

    file_path = DOCUMENT_DIR / safe_filename

    # Check whether document exists and has a supported extension
    if (
        not file_path.exists()
        or file_path.suffix.lower() not in {".pdf", ".txt"}
        or not file_path.is_file()
    ):
        raise HTTPException(
            status_code=404,
            detail="PDF or TXT document not found."
        )

    try:
        # Delete document chunks from ChromaDB
        vector_store = VectorStore()
        vector_store.delete_by_source(safe_filename)

        # Delete physical document
        file_path.unlink()

        return {
            "message": "Document deleted successfully",
            "filename": safe_filename,
            "status": "success"
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Document deletion failed."
        )

# Search documents endpoint
@app.get("/documents/search")
def search_documents(query: str):

    # Validate search query
    if not query.strip():
        raise HTTPException(
            status_code=400,
            detail="Search query cannot be empty."
        )

    try:
        # Initialize document retriever
        retriever = DocumentRetriever()

        # Search relevant document chunks
        results = retriever.retrieve(
            query,
            top_k=3
        )

        # Prepare search results
        documents = []

        for result in results:
            documents.append({
                "content": result["content"],
                "source": result["source"],
                "page": result["page"],
                "distance": result["distance"]
            })

        return {
            "query": query,
            "total_results": len(documents),
            "results": documents,
            "status": "success"
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Document search failed."
        )
