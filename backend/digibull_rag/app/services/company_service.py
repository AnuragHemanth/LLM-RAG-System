import sys
import os
from typing import Tuple, List
from pathlib import Path

# Fix the path to point to src/ directory
current_dir = Path(__file__).parent.parent  # Go up to app/
charan_path = current_dir.parent / "src"    # Go to digibull_rag/src/

print(f"🔍 Looking for Charan's files in: {charan_path}")
print(f"🔍 Files in src directory: {list(charan_path.glob('*.py'))}")

# Add Charan's src directory to Python path
sys.path.insert(0, str(charan_path))

# Also add loaders directory to path
loaders_path = charan_path / "loaders"
if loaders_path.exists():
    sys.path.insert(0, str(loaders_path))
    print(f"✅ Added loaders path: {loaders_path}")

try:
    # Import Charan's RAG system
    from build_index import DigibullRAGSystem
    print("✅ Successfully imported DigibullRAGSystem")
    CHARAN_SYSTEM_AVAILABLE = True
except ImportError as e:
    print(f"❌ Failed to import DigibullRAGSystem: {e}")
    CHARAN_SYSTEM_AVAILABLE = False

class CompanyService:
    def __init__(self):
        self.rag_system = None
        self.initialized = False
        
        # Charan's configuration - point to correct data directory
        self.config = {
            "sitemap_url": "https://digibull.ai/sitemap_index.xml",
            "chunk_size": 500,
            "chunk_overlap": 50,
            "embed_model": "nomic-embed-text",
            "llm_model": "gemma3:4b",
            "persist_dir": str(charan_path.parent / "data" / "chroma_db"),  # Point to digibull_rag/data/chroma_db
            "collection_name": "digibull_docs"
        }
        
        print(f"🗄️ ChromaDB will be stored at: {self.config['persist_dir']}")
    
    async def initialize(self):
        """Initialize Charan's RAG system"""
        if self.initialized:
            return
            
        print("🚀 Initializing Company Service with Charan's RAG...")
        
        if not CHARAN_SYSTEM_AVAILABLE:
            print("⚠️ Charan's system not available, using fallback...")
            self.initialized = True
            return
        
        try:
            # Create Charan's RAG system
            self.rag_system = DigibullRAGSystem(self.config)
            
            # Check if existing system exists (from your successful build_index.py run)
            persist_dir = Path(self.config["persist_dir"])
            print(f"🔍 Checking for existing ChromaDB at: {persist_dir}")
            
            if persist_dir.exists():
                print("📂 Loading existing Charan's RAG system...")
                system = self.rag_system.load_existing_system()
                if system:
                    self.rag_system = system
                    print("✅ Loaded existing RAG system successfully!")
                else:
                    print("🔧 Existing system failed, building new one...")
                    self.rag_system = self.rag_system.build_complete_system()
            else:
                print("🔧 Building new RAG system from scratch...")
                self.rag_system = self.rag_system.build_complete_system()
            
            self.initialized = True
            print("✅ Company Service initialized with Charan's RAG!")
            
        except Exception as e:
            print(f"❌ Error initializing Company Service: {e}")
            print(f"Full error details: {repr(e)}")
            self.initialized = True  # Continue with fallback
    
    async def ask_question(self, question: str, max_tokens: int = 512) -> Tuple[str, List[str], bool]:
        """Ask question using Charan's RAG system"""
        try:
            if not self.initialized:
                await self.initialize()
            
            print(f"🤖 Processing question: {question[:50]}...")
            
            if self.rag_system and CHARAN_SYSTEM_AVAILABLE:
                # Use Charan's ask_question method
                answer = self.rag_system.ask_question(question)
                
                # Get sources from vectorstore
                try:
                    if self.rag_system.vectorstore:
                        docs = self.rag_system.vectorstore.similarity_search(question, k=3)
                        sources = [doc.metadata.get('source', 'digibull.ai') for doc in docs]
                        sources = list(set(sources))  # Remove duplicates
                    else:
                        sources = ['digibull.ai']
                except:
                    sources = ['digibull.ai']
                
                print(f"✅ Charan's RAG response: {len(answer)} characters")
            else:
                # Fallback response
                answer = f"Fallback response for: {question}. Charan's RAG system is not available. This would normally provide detailed information about Digibull AI's services and solutions based on real web scraping data."
                sources = ['fallback_system']
                print("⚠️ Using fallback response")
            
            return answer, sources, False
            
        except Exception as e:
            print(f"❌ Error in Company Service ask_question: {e}")
            return f"Sorry, I encountered an error: {str(e)}", [], False
    
    async def process_pdf(self, file_path: str) -> Tuple[int, str]:
        """Process PDF (placeholder for now)"""
        try:
            print(f"📄 Processing PDF: {file_path}")
            # TODO: Implement PDF processing with Charan's system
            return 5, "success"
        except Exception as e:
            return 0, f"Error: {str(e)}"

# Singleton instance
company_service = CompanyService()
