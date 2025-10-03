"""Embedding management for vector store operations."""

from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma
from langchain.schema import Document
import os
from pathlib import Path

class EmbeddingManager:
    def __init__(self, model_name: str = "nomic-embed-text", persist_dir: str = "data/chroma_db"):
        self.model_name = model_name
        self.persist_dir = persist_dir
        self.embedder = None
        self.vectorstore = None
        
        # Create directory for vector store
        Path(persist_dir).mkdir(parents=True, exist_ok=True)
        
        # Initialize embedder
        self._initialize_embedder()
    
    def _initialize_embedder(self):
        """Initialize the embedding model."""
        try:
            self.embedder = OllamaEmbeddings(model=self.model_name)
            print(f"✅ Initialized embedder with model: {self.model_name}")
        except Exception as e:
            print(f"❌ Error initializing embedder: {e}")
            print(f"Make sure Ollama is running and model '{self.model_name}' is pulled")
            raise
    
    def create_vector_store(self, chunks, collection_name: str = "digibull_docs"):
        """Create and populate vector store with document chunks."""
        print(f"Creating vector store with {len(chunks)} chunks...")
        
        # Convert chunks to LangChain Documents with normalized metadata
        documents = []
        for c in chunks:
            meta = c.metadata or {}
            if not meta:
                meta = {"source": "unknown"}
            documents.append(Document(page_content=c.page_content, metadata=meta))
        
        # Create vector store
        try:
            self.vectorstore = Chroma.from_documents(
                documents=documents,
                embedding=self.embedder,
                collection_name=collection_name,
                persist_directory=self.persist_dir,
            )
            
            print(f"✅ Indexed {len(documents)} chunks into Chroma at '{self.persist_dir}' in collection '{collection_name}'")
            return self.vectorstore
            
        except Exception as e:
            print(f"❌ Error creating vector store: {e}")
            raise
    
    def load_existing_vector_store(self, collection_name: str = "digibull_docs"):
        """Load existing vector store from disk."""
        try:
            self.vectorstore = Chroma(
                collection_name=collection_name,
                persist_directory=self.persist_dir,
                embedding_function=self.embedder
            )
            print(f"✅ Loaded existing vector store from '{self.persist_dir}'")
            return self.vectorstore
        except Exception as e:
            print(f"❌ Error loading vector store: {e}")
            return None
    
    def test_similarity_search(self, query: str, k: int = 5):
        """Test similarity search functionality."""
        if not self.vectorstore:
            print("❌ Vector store not initialized")
            return []
        
        try:
            results = self.vectorstore.similarity_search(query, k=k)
            print(f"Found {len(results)} similar documents for query: '{query}'")
            
            for i, res in enumerate(results, 1):
                print(f"\n{i}. Source: {res.metadata.get('source', 'Unknown')}")
                print(f"   Content: {res.page_content[:160]}...")
            
            return results
        except Exception as e:
            print(f"❌ Error during similarity search: {e}")
            return []

# Usage example
if __name__ == "__main__":
    # Test embedding functionality
    embedding_manager = EmbeddingManager()
    
    # Test with some sample data
    test_query = "What services does Digibull AI offer?"
    print(f"Testing similarity search with query: '{test_query}'")
