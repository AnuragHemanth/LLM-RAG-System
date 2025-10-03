"""Text chunking utilities for document processing."""

from langchain.text_splitter import RecursiveCharacterTextSplitter
from typing import List, Dict, Any

class DocumentChunker:
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50, 
                 separators: List[str] = None):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        
        # Default separators for recursive splitting
        self.separators = separators or [
            "\n\n",  # Paragraphs
            "\n",    # Lines
            " ",     # Words
            ""       # Characters
        ]
        
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            separators=self.separators,
            length_function=len,
        )
    
    def chunk_documents(self, documents):
        """Split documents into chunks."""
        chunks = self.splitter.split_documents(documents)
        print(f"Split {len(documents)} documents into {len(chunks)} chunks")
        
        # Add chunk statistics
        self._print_chunk_stats(chunks)
        
        return chunks
    
    def chunk_text(self, text: str) -> List[str]:
        """Split a single text into chunks."""
        chunks = self.splitter.split_text(text)
        return chunks
    
    def _print_chunk_stats(self, chunks):
        """Print statistics about the chunks."""
        if not chunks:
            return
        
        chunk_lengths = [len(chunk.page_content) for chunk in chunks]
        avg_length = sum(chunk_lengths) / len(chunk_lengths)
        min_length = min(chunk_lengths)
        max_length = max(chunk_lengths)
        
        print(f"Chunk Statistics:")
        print(f"  Average length: {avg_length:.1f} characters")
        print(f"  Min length: {min_length} characters")
        print(f"  Max length: {max_length} characters")
        print(f"  Total chunks: {len(chunks)}")
    
    def optimize_chunk_size(self, documents, target_chunks: int = None):
        """Suggest optimal chunk size based on document collection."""
        total_chars = sum(len(doc.page_content) for doc in documents)
        
        if target_chunks:
            suggested_size = total_chars // target_chunks
            print(f"For {target_chunks} target chunks, suggested size: {suggested_size}")
            return suggested_size
        else:
            print(f"Total characters: {total_chars}")
            print(f"Current chunk size: {self.chunk_size}")
            estimated_chunks = total_chars // self.chunk_size
            print(f"Estimated chunks with current size: {estimated_chunks}")
            return estimated_chunks

# Usage example
if __name__ == "__main__":
    chunker = DocumentChunker(chunk_size=500, chunk_overlap=50)
    
    # Test with sample text
    sample_text = "This is a sample document that will be chunked. " * 50
    chunks = chunker.chunk_text(sample_text)
    print(f"Sample text chunked into {len(chunks)} pieces")
