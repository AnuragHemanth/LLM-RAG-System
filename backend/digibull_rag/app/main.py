#python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000

from fastapi import FastAPI, File, UploadFile, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import os
import shutil
from pathlib import Path

from models.requests import QueryRequest
from models.responses import UploadResponse, QueryResponse
from services.company_service import company_service
from services.women_service import women_health_service

# Create FastAPI app
app = FastAPI(
    title="Charan's RAG System API",
    description="FastAPI Backend using Charan's Working RAG System",
    version="3.0.0"
)

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create upload directories
os.makedirs("uploads/company", exist_ok=True)
os.makedirs("uploads/women_empowerment", exist_ok=True)

# Service mapping
services = {
    "company": company_service,
    "women_empowerment": women_health_service
}

@app.on_event("startup")
async def startup_event():
    """Initialize all services on startup"""
    print("🚀 Starting up Multi-LLM API with Charan's RAG...")
    for name, service in services.items():
        try:
            await service.initialize()
        except Exception as e:
            print(f"⚠️ Warning: {name} service failed to initialize: {e}")

@app.get("/")
async def root():
    return {
        "message": "Multi-LLM RAG API with Charan's System is running!",
        "available_llms": list(services.keys()),
        "version": "3.0.0",
        "company_llm": "Powered by Charan's RAG System",
        "women_llm": "Placeholder (Coming Soon)"
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy", 
        "message": "API is operational",
        "available_llms": list(services.keys())
    }

@app.post("/ask", response_model=QueryResponse)
async def ask_question(request: QueryRequest):
    try:
        # Get the appropriate service
        if request.llm_type not in services:
            raise HTTPException(status_code=400, detail=f"Unknown LLM type: {request.llm_type}")
        
        service = services[request.llm_type]
        
        # Ask question
        answer, sources, blocked = await service.ask_question(request.question, request.max_tokens)
        
        return QueryResponse(
            answer=answer,
            sources=sources,
            blocked=blocked,
            status="success",
            llm_type=request.llm_type
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Query failed: {str(e)}")

@app.post("/upload", response_model=UploadResponse)
async def upload_pdf(
    llm_type: str = Query(..., description="LLM type: 'company' or 'women_empowerment'"),
    file: UploadFile = File(...)
):
    try:
        # Validate file type
        if not file.filename.endswith('.pdf'):
            raise HTTPException(status_code=400, detail="Only PDF files are allowed")
        
        # Validate LLM type
        if llm_type not in services:
            raise HTTPException(status_code=400, detail=f"Unknown LLM type: {llm_type}")
        
        # Save file
        upload_dir = f"uploads/{llm_type}"
        file_path = os.path.join(upload_dir, file.filename)
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Process with appropriate service
        service = services[llm_type]
        chunks_created, status = await service.process_pdf(file_path)
        
        if status == "success":
            return UploadResponse(
                filename=file.filename,
                message=f"PDF processed successfully by {llm_type} service!",
                chunks_created=chunks_created,
                status="success",
                llm_type=llm_type
            )
        else:
            raise HTTPException(status_code=500, detail=status)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@app.get("/debug/test-company-rag")
async def test_company_rag():
    """Test Charan's RAG system directly"""
    try:
        test_question = "What services does Digibull AI offer?"
        answer, sources, blocked = await company_service.ask_question(test_question)
        
        return {
            "question": test_question,
            "answer": answer,
            "sources": sources,
            "answer_length": len(answer),
            "system_status": "working"
        }
    except Exception as e:
        return {"error": str(e)}

@app.get("/llms")
async def get_available_llms():
    return {
        "available_llms": list(services.keys()),
        "default": "company"
    }

@app.get("/debug/directory-structure")
async def debug_directory():
    """Debug directory structure and file locations"""
    try:
        current_dir = Path(__file__).parent
        parent_dir = current_dir.parent
        
        debug_info = {
            "current_file": str(Path(__file__)),
            "app_directory": str(current_dir),
            "parent_directory": str(parent_dir),
            "files_in_parent": [str(f.name) for f in parent_dir.glob("*.py")],
            "directories_in_parent": [str(f.name) for f in parent_dir.iterdir() if f.is_dir()],
            "build_index_exists": (parent_dir / "build_index.py").exists(),
            "data_directory_exists": (parent_dir / "data").exists(),
            "chroma_db_exists": (parent_dir / "data" / "chroma_db").exists()
        }
        
        return debug_info
    except Exception as e:
        return {"error": str(e)}
@app.get("/debug/test-she-health")
async def test_she_health():
    """Test SHE Health Assistant directly"""
    try:
        test_questions = [
            "What should I know about pregnancy care?",
            "How do I take care of a newborn baby?",
            "What are signs of postpartum depression?"
        ]
        
        results = []
        for question in test_questions:
            answer, sources, blocked = await women_health_service.ask_question(question)
            results.append({
                "question": question,
                "answer": answer[:200] + "..." if len(answer) > 200 else answer,
                "sources": sources,
                "blocked": blocked
            })
        
        status = await women_health_service.get_health_status()
        
        return {
            "she_system_status": status,
            "test_results": results
        }
    except Exception as e:
        return {"error": str(e)}