"""Create embeddings for SHE Health Assistant using Ollama."""

import json
import os
import time
from pathlib import Path
from typing import List, Dict

from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma
from langchain.schema import Document

class SHEEmbeddingManager:
    def __init__(self, 
                 chunks_file="data/processed/chunks/json/all_chunks.json",
                 embed_model="nomic-embed-text",
                 persist_dir="data/chroma_db",
                 collection_name="she_health_docs"):
        
        self.chunks_file = Path(chunks_file)
        self.embed_model = embed_model
        self.persist_dir = persist_dir
        self.collection_name = collection_name
        
        # Create directories
        Path(persist_dir).mkdir(parents=True, exist_ok=True)
        
        # Initialize embedder
        self.embedder = None
        self.vectorstore = None
        
        print(f"🚀 SHE Embedding Manager initialized")
        print(f"   Chunks file: {self.chunks_file}")
        print(f"   Model: {self.embed_model}")
        print(f"   Vector DB: {self.persist_dir}")
        print(f"   Collection: {self.collection_name}")
    
    def initialize_ollama_embedder(self):
        """Initialize Ollama embeddings."""
        print(f"\n🔧 Initializing Ollama embedder...")
        print(f"   Model: {self.embed_model}")
        print(f"   Make sure Ollama is running: 'ollama serve'")
        print(f"   Make sure model is pulled: 'ollama pull {self.embed_model}'")
        
        try:
            self.embedder = OllamaEmbeddings(model=self.embed_model)
            
            # Test the embedder with a small text
            test_text = "This is a test for health embedding"
            test_embedding = self.embedder.embed_query(test_text)
            
            print(f"✅ Ollama embedder initialized successfully!")
            print(f"   Embedding dimension: {len(test_embedding)}")
            return True
            
        except Exception as e:
            print(f"❌ Error initializing Ollama embedder: {e}")
            print(f"\n🔧 Troubleshooting:")
            print(f"   1. Start Ollama server: ollama serve")
            print(f"   2. Pull embedding model: ollama pull {self.embed_model}")
            print(f"   3. Check if Ollama is accessible at http://localhost:11434")
            return False
    
    def load_chunks(self) -> List[Document]:
        """Load chunks from JSON file and convert to Documents."""
        print(f"\n📚 Loading chunks from: {self.chunks_file}")
        
        if not self.chunks_file.exists():
            print(f"❌ Chunks file not found: {self.chunks_file}")
            print(f"   Please run the chunking script first!")
            return []
        
        try:
            with open(self.chunks_file, 'r', encoding='utf-8') as f:
                chunks_data = json.load(f)
            
            print(f"✅ Loaded {len(chunks_data)} chunks from JSON")
            
            # Convert to LangChain Documents
            documents = []
            for chunk_data in chunks_data:
                doc = Document(
                    page_content=chunk_data['content'],
                    metadata=chunk_data['metadata']
                )
                documents.append(doc)
            
            # Print chunk statistics
            categories = {}
            total_words = 0
            
            for doc in documents:
                category = doc.metadata.get('category', 'unknown')
                categories[category] = categories.get(category, 0) + 1
                total_words += len(doc.page_content.split())
            
            print(f"\n📊 Chunk Statistics:")
            print(f"   Total chunks: {len(documents):,}")
            print(f"   Total words: {total_words:,}")
            print(f"   Categories:")
            for cat, count in sorted(categories.items()):
                print(f"     - {cat}: {count} chunks")
            
            return documents
            
        except Exception as e:
            print(f"❌ Error loading chunks: {e}")
            return []
    
    def create_vector_database(self, documents: List[Document]) -> bool:
        """Create vector database with embeddings."""
        if not documents:
            print("❌ No documents to embed!")
            return False
        
        if not self.embedder:
            print("❌ Embedder not initialized!")
            return False
        
        print(f"\n🔮 Creating vector database...")
        print(f"   Processing {len(documents)} documents")
        print(f"   This may take several minutes...")
        
        start_time = time.time()
        
        try:
            # Create Chroma vector store
            self.vectorstore = Chroma.from_documents(
                documents=documents,
                embedding=self.embedder,
                collection_name=self.collection_name,
                persist_directory=self.persist_dir,
            )
            
            end_time = time.time()
            processing_time = end_time - start_time
            
            print(f"✅ Vector database created successfully!")
            print(f"   Processing time: {processing_time:.2f} seconds")
            print(f"   Average time per document: {processing_time/len(documents):.3f} seconds")
            print(f"   Database saved to: {self.persist_dir}")
            
            return True
            
        except Exception as e:
            print(f"❌ Error creating vector database: {e}")
            return False
    
    def test_vector_database(self):
        """Test the vector database with sample queries."""
        if not self.vectorstore:
            print("❌ Vector database not available for testing!")
            return
        
        print(f"\n🧪 Testing vector database...")
        
        # Test queries for health assistant
        test_queries = [
            "pregnancy care and prenatal health",
            "newborn baby feeding and care",
            "postpartum depression and mental health",
            "emergency contacts for women",
            "breastfeeding and lactation support",
            "nutrition during pregnancy"
        ]
        
        for i, query in enumerate(test_queries, 1):
            print(f"\n🔍 Test Query {i}: '{query}'")
            
            try:
                # Search for similar documents
                results = self.vectorstore.similarity_search(query, k=3)
                
                print(f"   Found {len(results)} relevant documents:")
                for j, doc in enumerate(results, 1):
                    category = doc.metadata.get('category', 'unknown')
                    source = doc.metadata.get('source', 'unknown')
                    content_preview = doc.page_content[:100].replace('\n', ' ')
                    
                    print(f"     {j}. Category: {category}")
                    print(f"        Source: {source}")
                    print(f"        Preview: {content_preview}...")
                    
            except Exception as e:
                print(f"     ❌ Error with query: {e}")
    
    def save_embedding_info(self, documents: List[Document]):
        """Save embedding information and statistics."""
        info_dir = Path(self.persist_dir) / "info"
        info_dir.mkdir(exist_ok=True)
        
        # Collect statistics
        categories = {}
        sources = set()
        total_words = 0
        total_chars = 0
        
        for doc in documents:
            category = doc.metadata.get('category', 'unknown')
            source = doc.metadata.get('source', 'unknown')
            
            categories[category] = categories.get(category, 0) + 1
            sources.add(source)
            total_words += len(doc.page_content.split())
            total_chars += len(doc.page_content)
        
        # Create info summary
        embedding_info = {
            'model': self.embed_model,
            'collection_name': self.collection_name,
            'total_documents': len(documents),
            'total_words': total_words,
            'total_characters': total_chars,
            'unique_sources': len(sources),
            'categories': categories,
            'creation_timestamp': time.time(),
            'creation_date': time.strftime("%Y-%m-%d %H:%M:%S")
        }
        
        # Save to JSON
        info_file = info_dir / "embedding_info.json"
        with open(info_file, 'w', encoding='utf-8') as f:
            json.dump(embedding_info, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Embedding info saved to: {info_file}")
    
    def load_existing_database(self) -> bool:
        """Load existing vector database."""
        print(f"\n📂 Checking for existing vector database...")
        
        db_path = Path(self.persist_dir)
        if not db_path.exists() or not any(db_path.iterdir()):
            print(f"❌ No existing database found at: {self.persist_dir}")
            return False
        
        try:
            self.vectorstore = Chroma(
                collection_name=self.collection_name,
                persist_directory=self.persist_dir,
                embedding_function=self.embedder
            )
            
            # Test if it works
            test_results = self.vectorstore.similarity_search("test query", k=1)
            
            print(f"✅ Existing database loaded successfully!")
            print(f"   Collection: {self.collection_name}")
            print(f"   Location: {self.persist_dir}")
            return True
            
        except Exception as e:
            print(f"❌ Error loading existing database: {e}")
            return False
    
    def run_complete_embedding_pipeline(self):
        """Run the complete embedding pipeline."""
        print("🚀 Starting SHE Health Assistant Embedding Pipeline")
        print("=" * 60)
        
        # Step 1: Initialize embedder
        if not self.initialize_ollama_embedder():
            print("❌ Pipeline failed at embedder initialization")
            return False
        
        # Step 2: Check for existing database
        if self.load_existing_database():
            print("\n🤔 Existing database found!")
            choice = input("Do you want to:\n1. Use existing database\n2. Recreate database\nEnter choice (1 or 2): ").strip()
            
            if choice == "1":
                print("✅ Using existing database")
                self.test_vector_database()
                return True
            elif choice == "2":
                print("🔄 Recreating database...")
                # Continue with pipeline
            else:
                print("❌ Invalid choice. Exiting.")
                return False
        
        # Step 3: Load chunks
        documents = self.load_chunks()
        if not documents:
            print("❌ Pipeline failed at chunk loading")
            return False
        
        # Step 4: Create vector database
        if not self.create_vector_database(documents):
            print("❌ Pipeline failed at vector database creation")
            return False
        
        # Step 5: Save embedding info
        self.save_embedding_info(documents)
        
        # Step 6: Test the database
        self.test_vector_database()
        
        print("\n🎉 SHE Health Assistant Embedding Pipeline Complete!")
        print("=" * 60)
        print(f"✅ Vector database ready at: {self.persist_dir}")
        print(f"✅ Collection name: {self.collection_name}")
        print(f"✅ Ready for RAG system integration!")
        
        return True

# Main execution
if __name__ == "__main__":
    print("🏥 SHE (Safe Health for Every Woman) - Embedding Creator")
    print("=" * 60)
    
    # Check prerequisites
    print("\n📋 Prerequisites Check:")
    print("1. ✅ Ollama should be running: 'ollama serve'")
    print("2. ✅ Model should be pulled: 'ollama pull nomic-embed-text'")
    print("3. ✅ Chunks should be created: run chunking script first")
    
    proceed = input("\nAll prerequisites met? (y/n): ").strip().lower()
    if proceed != 'y':
        print("❌ Please complete prerequisites first")
        exit(1)
    
    # Create embedding manager
    embedding_manager = SHEEmbeddingManager()
    
    # Run the pipeline
    success = embedding_manager.run_complete_embedding_pipeline()
    
    if success:
        print(f"\n🎊 SUCCESS! Your SHE Health Assistant is ready for the next step!")
        print(f"Next: Run the main application to start the chatbot")
    else:
        print(f"\n💥 FAILED! Please check the errors above and try again")
