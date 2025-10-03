"""Web loader for scraping and processing website content."""

import re
from bs4 import BeautifulSoup
import nest_asyncio
from langchain_community.document_loaders.sitemap import SitemapLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from docx import Document as DocxDocument
import os
from pathlib import Path

nest_asyncio.apply()

class WebLoader:
    def __init__(self, sitemap_url: str, chunk_size: int = 500, chunk_overlap: int = 50):
        self.sitemap_url = sitemap_url
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.docs = []
        self.chunks = []
        
        # Ensure output directory exists
        os.makedirs("data/processed", exist_ok=True)
    
    def clean_text(self, text: str) -> str:
        """Remove HTML tags and normalize whitespace."""
        soup = BeautifulSoup(text, "html.parser")
        text = soup.get_text()
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
    
    def load_from_sitemap(self):
        """Load documents from sitemap URL."""
        print(f"Loading from sitemap: {self.sitemap_url}")
        
        loader = SitemapLoader(
            web_path=self.sitemap_url,
            restrict_to_same_domain=True,
            continue_on_failure=True,
            max_depth=3
        )
        
        self.docs = loader.load()
        print(f"Fetched {len(self.docs)} raw docs")
        
        # Clean text content
        for doc in self.docs:
            doc.page_content = self.clean_text(doc.page_content)
        
        return self.docs
    
    def chunk_documents(self):
        """Split documents into chunks for processing."""
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size, 
            chunk_overlap=self.chunk_overlap
        )
        self.chunks = splitter.split_documents(self.docs)
        print(f"Chunks ready: {len(self.chunks)}")
        return self.chunks
    
    def save_to_docx(self, filename: str = "data/processed/digibull_cleaned_chunks.docx"):
        """Save chunks to Word document."""
        docx = DocxDocument()
        
        for i, chunk in enumerate(self.chunks):
            docx.add_heading(f"Chunk {i+1}", level=2)
            docx.add_paragraph(chunk.page_content)
            if "source" in chunk.metadata:
                docx.add_paragraph(f"Source: {chunk.metadata['source']}", style="Intense Quote")
        
        docx.save(filename)
        print(f"✅ Saved cleaned & chunked docs into {filename}")
    
    def process_website(self):
        """Complete website processing pipeline."""
        self.load_from_sitemap()
        self.chunk_documents()
        self.save_to_docx()
        return self.chunks

# Usage example
if __name__ == "__main__":
    loader = WebLoader("https://digibull.ai/sitemap_index.xml")
    chunks = loader.process_website()
