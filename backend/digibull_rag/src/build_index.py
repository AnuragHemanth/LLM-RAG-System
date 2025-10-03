"""Main index builder that orchestrates the complete RAG pipeline."""

import os
import sys
from pathlib import Path

# Add loaders directory to Python path
sys.path.append('loaders')

from web_loader import WebLoader
from embed import EmbeddingManager
from chunking import DocumentChunker
from langchain_ollama import OllamaLLM
from langchain.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

class DigibullRAGSystem:
    def __init__(self, config: dict = None):
        # Default configuration
        self.config = config or {
            "sitemap_url": "https://digibull.ai/sitemap_index.xml",
            "chunk_size": 500,
            "chunk_overlap": 50,
            "embed_model": "nomic-embed-text",
            "llm_model": "gemma3:4b",
            "persist_dir": "data/chroma_db",
            "collection_name": "digibull_docs"
        }
        
        # Initialize components
        self.web_loader = None
        self.chunker = None
        self.embedding_manager = None
        self.llm = None
        self.rag_chain = None
        
        # Data storage
        self.chunks = []
        self.vectorstore = None
    
    def setup_directories(self):
        """Create necessary directories."""
        directories = ["data", "data/raw", "data/processed", "data/chroma_db"]
        for directory in directories:
            Path(directory).mkdir(parents=True, exist_ok=True)
        print("✅ Directories created")
    
    def load_and_process_data(self):
        """Load and process web data."""
        print("\n🌐 Step 1: Loading and processing web data...")
        
        self.web_loader = WebLoader(
            sitemap_url=self.config["sitemap_url"],
            chunk_size=self.config["chunk_size"],
            chunk_overlap=self.config["chunk_overlap"]
        )
        
        self.chunks = self.web_loader.process_website()
        return self.chunks
    
    def create_embeddings(self):
        """Create embeddings and vector store."""
        print("\n🔮 Step 2: Creating embeddings...")
        
        self.embedding_manager = EmbeddingManager(
            model_name=self.config["embed_model"],
            persist_dir=self.config["persist_dir"]
        )
        
        self.vectorstore = self.embedding_manager.create_vector_store(
            self.chunks,
            collection_name=self.config["collection_name"]
        )
        
        return self.vectorstore
    
    def setup_llm_and_rag(self):
        """Setup LLM and RAG chain."""
        print("\n🤖 Step 3: Setting up LLM and RAG chain...")
        
        # Initialize LLM
        self.llm = OllamaLLM(model=self.config["llm_model"])
        print(f"✅ Initialized LLM: {self.config['llm_model']}")
        
        # Create prompt template
        company_qa_template = """You are an AI assistant specialized in answering questions about Digibull AI company based on the provided context.

Context from company documents:
{context}

Question: {question}

Instructions:
- Answer the question using ONLY the information provided in the context above
- Be specific and detailed in your response
- If the context doesn't contain enough information to answer the question, say "I don't have enough information in the provided context to answer that question"
- Focus on being helpful and accurate about the company's services, solutions, and offerings
- Do not make up or hallucinate information not present in the context
- Provide structured, clear answers that highlight key points about the company

Answer:"""
        
        prompt = PromptTemplate(
            input_variables=["context", "question"],
            template=company_qa_template
        )
        
        # Create RAG chain
        def format_docs(docs):
            return "\n\n".join([d.page_content for d in docs])
        
        retriever = self.vectorstore.as_retriever(search_kwargs={"k": 5})
        
        self.rag_chain = (
            {"context": retriever | format_docs, "question": RunnablePassthrough()}
            | prompt
            | self.llm
            | StrOutputParser()
        )
        
        print("✅ RAG chain created successfully")
        return self.rag_chain
    
    def ask_question(self, question: str) -> str:
        """Ask a question to the RAG system."""
        try:
            response = self.rag_chain.invoke(question)
            return response.strip()
        except Exception as e:
            return f"Error processing question: {str(e)}"
    
    def run_example_questions(self):
        """Run a set of example questions."""
        example_questions = [
            "What services does Digibull AI offer?",
            "What is SmartStart?", 
            "How does Digibull help with sales processes?",
            "What branding services are available?",
            "What technology solutions does the company provide?",
            "What makes Digibull different from competitors?",
            "How can Digibull help improve my sales team performance?"
        ]
        
        print("\n=== Example Q&A ===")
        for q in example_questions:
            print(f"\nQ: {q}")
            answer = self.ask_question(q)
            print(f"A: {answer}")
            print("-" * 80)
    
    def interactive_chat(self):
        """Start interactive chat session."""
        print(f"\n✅ RAG system ready with {self.config['llm_model']}! Ask questions about Digibull AI.")
        print("Enhanced with Gemma 3's improved reasoning and multilingual capabilities.")
        print("Type 'quit' to exit.\n")

        while True:
            user_question = input("\n🤖 Ask about the company: ").strip()
            
            if user_question.lower() in ['quit', 'exit', 'q']:
                print("Goodbye!")
                break
            
            if not user_question:
                continue
                
            print("\n💭 Thinking...")
            answer = self.ask_question(user_question)
            print(f"\n📖 Answer:\n{answer}")
            print("-" * 80)
    
    def build_complete_system(self):
        """Build the complete RAG system."""
        print("🚀 Building Digibull AI RAG System...")
        
        # Setup
        self.setup_directories()
        
        # Data processing
        self.load_and_process_data()
        
        # Embeddings
        self.create_embeddings()
        
        # LLM and RAG
        self.setup_llm_and_rag()
        
        print("\n🎉 RAG System built successfully!")
        return self
    
    def load_existing_system(self):
        """Load existing system from disk."""
        print("📂 Loading existing RAG system...")
        
        # Initialize embedding manager and load existing vector store
        self.embedding_manager = EmbeddingManager(
            model_name=self.config["embed_model"],
            persist_dir=self.config["persist_dir"]
        )
        
        self.vectorstore = self.embedding_manager.load_existing_vector_store(
            collection_name=self.config["collection_name"]
        )
        
        if self.vectorstore:
            self.setup_llm_and_rag()
            print("✅ Existing system loaded successfully!")
            return self
        else:
            print("❌ No existing system found. Please build from scratch.")
            return None

def main():
    """Main function to run the system."""
    # Configuration
    config = {
        "sitemap_url": "https://digibull.ai/sitemap_index.xml",
        "chunk_size": 500,
        "chunk_overlap": 50,
        "embed_model": "nomic-embed-text",
        "llm_model": "gemma3:4b",
        "persist_dir": "data/chroma_db",
        "collection_name": "digibull_docs"
    }
    
    # Initialize system
    rag_system = DigibullRAGSystem(config)
    
    # Check if existing system exists
    if Path(config["persist_dir"]).exists():
        print("Found existing vector store. Do you want to:")
        print("1. Load existing system")
        print("2. Rebuild from scratch")
        choice = input("Enter choice (1 or 2): ").strip()
        
        if choice == "1":
            system = rag_system.load_existing_system()
            if not system:
                system = rag_system.build_complete_system()
        else:
            system = rag_system.build_complete_system()
    else:
        system = rag_system.build_complete_system()
    
    # Choose interaction mode
    print("\nChoose interaction mode:")
    print("1. Run example questions")
    print("2. Interactive chat")
    print("3. Both")
    
    mode = input("Enter choice (1, 2, or 3): ").strip()
    
    if mode == "1":
        system.run_example_questions()
    elif mode == "2":
        system.interactive_chat()
    elif mode == "3":
        system.run_example_questions()
        system.interactive_chat()
    else:
        print("Invalid choice. Starting example questions...")
        system.run_example_questions()

if __name__ == "__main__":
    main()
