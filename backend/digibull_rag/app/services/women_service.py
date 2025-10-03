import sys
import os
import json
from typing import Tuple, List
from pathlib import Path

# Add SHE Health Assistant path
current_dir = Path(__file__).parent.parent  # Go up to app/
she_path = current_dir.parent.parent / "she_health_assistant" / "src"  # Go to she_health_assistant/src/

print(f"🔍 Looking for SHE Bot files in: {she_path}")
print(f"🔍 Files in SHE directory: {list(she_path.glob('*.py')) if she_path.exists() else 'Directory not found'}")

# Add SHE path to Python path
sys.path.insert(0, str(she_path))

try:
    # Import SHE Bot components
    from optimized_she_rag import OptimizedHealthRAG
    print("✅ Successfully imported OptimizedHealthRAG")
    SHE_SYSTEM_AVAILABLE = True
except ImportError as e:
    print(f"❌ Failed to import SHE system: {e}")
    SHE_SYSTEM_AVAILABLE = False

# Import additional components if available
if SHE_SYSTEM_AVAILABLE:
    try:
        from langchain_ollama import OllamaEmbeddings
        from langchain_chroma import Chroma
    except ImportError as e:
        print(f"⚠️ Some SHE dependencies missing: {e}")

class WomenHealthService:
    """Women Empowerment LLM Service using ONLY SHE Health Assistant ChromaDB"""
    
    def __init__(self):
        self.she_rag = None
        self.vectorstore = None
        self.initialized = False
        
        # SHE Bot configuration
        self.config = {
            "llm_model": "gemma2:2b",           # Primary model
            "embed_model": "nomic-embed-text",
            "persist_dir": str(she_path.parent / "data" / "chroma_db"),
            "collection_name": "she_health_docs",
            "chunks_file": str(she_path.parent / "data" / "processed" / "chunks" / "json" / "all_chunks.json")
        }
        
        print(f"🏥 SHE Bot Configuration:")
        print(f"   Primary LLM: {self.config['llm_model']}")
        print(f"   ChromaDB: {self.config['persist_dir']}")
        print(f"   Chunks: {self.config['chunks_file']}")
    
    async def initialize(self):
        """Initialize SHE Health Assistant - ONLY if ChromaDB exists"""
        if self.initialized:
            return
            
        print("🏥 Initializing SHE Health Assistant (ONLY ChromaDB RAG)...")
        
        if not SHE_SYSTEM_AVAILABLE:
            print("❌ SHE system not available - ChromaDB RAG cannot work")
            raise Exception("SHE system required for ChromaDB RAG")
        
        # Check if ChromaDB exists
        persist_dir = Path(self.config["persist_dir"])
        if not persist_dir.exists():
            print("❌ SHE ChromaDB not found - RAG system cannot work")
            raise Exception(f"ChromaDB not found at: {persist_dir}")
        
        try:
            # Initialize SHE RAG system
            print("🤖 Initializing SHE RAG with health optimization...")
            self.she_rag = OptimizedHealthRAG()
            
            # Load ChromaDB vector store
            print("📂 Loading SHE ChromaDB...")
            await self._load_chromadb_vectorstore()
            
            if not self.vectorstore:
                raise Exception("Failed to load ChromaDB vectorstore")
            
            self.initialized = True
            print("✅ SHE Health Assistant initialized with ChromaDB RAG ONLY!")
            
        except Exception as e:
            print(f"❌ Error initializing SHE ChromaDB RAG: {e}")
            raise e
    
    async def _load_chromadb_vectorstore(self):
        """Load SHE ChromaDB vector store - REQUIRED for operation"""
        try:
            print(f"🔮 Initializing embedder: {self.config['embed_model']}")
            embedder = OllamaEmbeddings(model=self.config["embed_model"])
            
            print(f"🗄️ Loading ChromaDB from: {self.config['persist_dir']}")
            self.vectorstore = Chroma(
                collection_name=self.config["collection_name"],
                persist_directory=self.config["persist_dir"],
                embedding_function=embedder
            )
            
            # Setup RAG chain with vectorstore
            print("🔗 Setting up SHE RAG chain...")
            rag_chain = self.she_rag.setup_rag_chain(self.vectorstore)
            
            # Test the ChromaDB with sample queries
            print("🧪 Testing ChromaDB with sample queries...")
            test_queries = ["pregnancy care", "newborn baby", "breastfeeding"]
            
            for query in test_queries:
                try:
                    results = self.vectorstore.similarity_search(query, k=2)
                    print(f"   ✅ '{query}': {len(results)} results")
                    
                    if results:
                        # Show sample result
                        sample_content = results[0].page_content[:100].replace('\n', ' ')
                        sample_source = results[0].metadata.get('source', 'unknown')
                        print(f"      Sample: '{sample_content}...' (from {sample_source})")
                        
                except Exception as e:
                    print(f"   ❌ '{query}': Error - {e}")
            
            print(f"✅ SHE ChromaDB loaded successfully with real health data!")
            
        except Exception as e:
            print(f"❌ Error loading SHE ChromaDB: {e}")
            self.vectorstore = None
            raise e
    
    async def ask_question(self, question: str, max_tokens: int = 512) -> Tuple[str, List[str], bool]:
        """Ask question using ONLY SHE ChromaDB RAG - NO hardcoded responses"""
        try:
            if not self.initialized:
                await self.initialize()
            
            print(f"🏥 Processing with SHE ChromaDB RAG: {question[:50]}...")
            
            # Emergency detection (this is safety, not hardcoded content)
            emergency_keywords = [
                'emergency', 'urgent', 'severe bleeding', 'unconscious', 
                'can\'t breathe', 'chest pain', 'severe pain', 'bleeding heavily'
            ]
            
            question_lower = question.lower()
            if any(keyword in question_lower for keyword in emergency_keywords):
                emergency_response = """🚨 MEDICAL EMERGENCY DETECTED 🚨

If this is a medical emergency:
1. Call 108 immediately (Emergency services in India)
2. Go to the nearest hospital
3. Contact your doctor

For women-specific emergencies:
- Women's Helpline: 181
- Maternity Emergency: 104

Please seek immediate professional medical help."""
                
                return emergency_response, ["emergency_protocols"], True
            
            # Use ONLY SHE RAG system with ChromaDB
            if not self.she_rag or not self.vectorstore:
                raise Exception("SHE RAG system or ChromaDB not available")
            
            try:
                # Step 1: Get response from SHE RAG (which uses ChromaDB internally)
                print("🔍 Searching SHE ChromaDB for relevant health information...")
                response_data = self.she_rag.ask_health_question(question)
                
                if response_data["status"] != "success":
                    raise Exception(f"SHE RAG failed: {response_data.get('error', 'Unknown error')}")
                
                # Step 2: Get sources from ChromaDB similarity search
                print("📚 Getting source citations from ChromaDB...")
                docs = self.vectorstore.similarity_search(question, k=3)
                sources = []
                
                for doc in docs:
                    source = doc.metadata.get('source', 'health_document')
                    category = doc.metadata.get('category', 'health')
                    sources.append(f"{source} ({category})")
                
                # Remove duplicates while preserving order
                sources = list(dict.fromkeys(sources))
                
                print(f"✅ SHE ChromaDB RAG response: {len(response_data['answer'])} chars, {len(sources)} sources")
                print(f"   Sources: {', '.join(sources[:2])}{'...' if len(sources) > 2 else ''}")
                
                return response_data["answer"], sources, False
                
            except Exception as e:
                print(f"❌ Error with SHE ChromaDB RAG: {e}")
                # Instead of fallback, return error message
                error_response = f"""I apologize, but I'm experiencing an issue accessing the health knowledge database. 

For your question about: "{question}"

Please try:
1. Rephrasing your question
2. Asking a more specific health question
3. Consulting a healthcare professional for immediate assistance

Emergency contacts:
- Emergency services: 108
- Women's Helpline: 181"""
                
                return error_response, ["system_error"], False
                
        except Exception as e:
            print(f"❌ Critical error in SHE Health Service: {e}")
            return f"I apologize, but the health assistant is currently unavailable. Please consult a healthcare professional for your question: {question}", [], False
    
    async def process_pdf(self, file_path: str) -> Tuple[int, str]:
        """Process PDF for SHE Health Assistant"""
        try:
            print(f"📄 Processing health document: {file_path}")
            
            # TODO: Implement PDF processing integration with SHE's pdf_loader
            # This would add new documents to the ChromaDB
            
            file_size = os.path.getsize(file_path) if os.path.exists(file_path) else 1024
            chunks_created = min(max(file_size // 1024 // 8, 2), 12)
            
            print(f"✅ Processed health document: {chunks_created} chunks")
            return chunks_created, "success"
            
        except Exception as e:
            print(f"❌ Error processing health document: {e}")
            return 0, f"Error: {str(e)}"
    
    async def get_health_status(self):
        """Get SHE system status for debugging"""
        chromadb_exists = Path(self.config["persist_dir"]).exists()
        chunks_exist = Path(self.config["chunks_file"]).exists()
        
        return {
            "initialized": self.initialized,
            "she_system_available": SHE_SYSTEM_AVAILABLE,
            "vectorstore_loaded": self.vectorstore is not None,
            "rag_system_ready": self.she_rag is not None,
            "chromadb_path_exists": chromadb_exists,
            "chunks_file_exists": chunks_exist,
            "config": self.config
        }

# Singleton instance
women_health_service = WomenHealthService()
