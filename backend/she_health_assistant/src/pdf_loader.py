"""Advanced PDF extraction using multiple libraries for better accuracy."""

import os
import fitz  # PyMuPDF
import pdfplumber
from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader
import json

class AdvancedPDFExtractor:
    def __init__(self, pdf_dir="data/pdfs", output_dir="data/processed"):
        self.pdf_dir = pdf_dir
        self.output_dir = output_dir
        Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    def extract_with_pymupdf(self, pdf_path):
        """Extract using PyMuPDF (best for text)."""
        try:
            doc = fitz.open(pdf_path)
            text = ""
            for page_num in range(doc.page_count):
                page = doc.load_page(page_num)
                text += page.get_text()
            doc.close()
            return text.strip()
        except Exception as e:
            print(f"PyMuPDF error for {pdf_path}: {e}")
            return ""
    
    def extract_with_pdfplumber(self, pdf_path):
        """Extract using pdfplumber (good for tables)."""
        try:
            text = ""
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
                    
                    # Extract tables if any
                    tables = page.extract_tables()
                    for table in tables:
                        for row in table:
                            if row:
                                text += " | ".join([cell or "" for cell in row]) + "\n"
            
            return text.strip()
        except Exception as e:
            print(f"PDFplumber error for {pdf_path}: {e}")
            return ""
    
    def extract_with_langchain(self, pdf_path):
        """Extract using LangChain PyPDFLoader."""
        try:
            loader = PyPDFLoader(pdf_path)
            documents = loader.load()
            return "\n".join([doc.page_content for doc in documents])
        except Exception as e:
            print(f"LangChain error for {pdf_path}: {e}")
            return ""
    
    def extract_best_text(self, pdf_path):
        """Try multiple methods and return the best result."""
        methods = {
            'pymupdf': self.extract_with_pymupdf,
            'pdfplumber': self.extract_with_pdfplumber,
            'langchain': self.extract_with_langchain
        }
        
        results = {}
        
        for method_name, method_func in methods.items():
            try:
                text = method_func(pdf_path)
                results[method_name] = {
                    'text': text,
                    'word_count': len(text.split()) if text else 0,
                    'success': bool(text and len(text.strip()) > 50)
                }
            except Exception as e:
                results[method_name] = {
                    'text': '',
                    'word_count': 0,
                    'success': False,
                    'error': str(e)
                }
        
        # Choose the best result (most words extracted)
        best_method = max(results.keys(), key=lambda k: results[k]['word_count'])
        best_text = results[best_method]['text']
        
        return best_text, results, best_method
    
    def process_all_pdfs(self):
        """Process all PDFs with multiple extraction methods."""
        pdf_files = list(Path(self.pdf_dir).glob("*.pdf"))
        
        if not pdf_files:
            print(f"No PDF files found in {self.pdf_dir}")
            return
        
        print(f"Found {len(pdf_files)} PDF files")
        
        all_results = {}
        successful_extractions = 0
        
        for i, pdf_file in enumerate(pdf_files, 1):
            print(f"\n📄 Processing {i}/{len(pdf_files)}: {pdf_file.name}")
            
            best_text, method_results, best_method = self.extract_best_text(str(pdf_file))
            
            if best_text and len(best_text.strip()) > 50:
                # Save individual file
                output_file = Path(self.output_dir) / f"{pdf_file.stem}_extracted.txt"
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(f"SOURCE: {pdf_file.name}\n")
                    f.write(f"EXTRACTION METHOD: {best_method}\n")
                    f.write(f"{'='*60}\n\n")
                    f.write(best_text)
                
                all_results[pdf_file.name] = {
                    'filename': pdf_file.name,
                    'best_method': best_method,
                    'text': best_text,
                    'word_count': len(best_text.split()),
                    'char_count': len(best_text),
                    'method_results': method_results
                }
                
                successful_extractions += 1
                print(f"✅ Success: {len(best_text.split())} words (using {best_method})")
            else:
                print(f"❌ Failed: Could not extract meaningful text")
                all_results[pdf_file.name] = {
                    'filename': pdf_file.name,
                    'success': False,
                    'method_results': method_results
                }
        
        # Save comprehensive results
        results_file = Path(self.output_dir) / "extraction_results.json"
        with open(results_file, 'w', encoding='utf-8') as f:
            json.dump(all_results, f, indent=2, ensure_ascii=False)
        
        # Create combined file of all successful extractions
        if successful_extractions > 0:
            combined_file = Path(self.output_dir) / "all_health_documents_combined.txt"
            with open(combined_file, 'w', encoding='utf-8') as f:
                f.write("COMBINED HEALTH DOCUMENTS\n")
                f.write("="*60 + "\n\n")
                
                for filename, data in all_results.items():
                    if data.get('text'):
                        f.write(f"\n{'#'*60}\n")
                        f.write(f"SOURCE: {filename}\n")
                        f.write(f"METHOD: {data['best_method']}\n")
                        f.write(f"WORDS: {data['word_count']}\n")
                        f.write(f"{'#'*60}\n\n")
                        f.write(data['text'])
                        f.write("\n\n")
        
        # Print final summary
        total_words = sum(data.get('word_count', 0) for data in all_results.values())
        
        print(f"\n🎉 EXTRACTION COMPLETE!")
        print(f"✅ Successful extractions: {successful_extractions}/{len(pdf_files)}")
        print(f"📊 Total words extracted: {total_words:,}")
        print(f"💾 Results saved to: {self.output_dir}")

# Run the advanced extraction
if __name__ == "__main__":
    print("🚀 Starting advanced PDF extraction...")
    
    # Install required packages first
    print("\n📦 Make sure you have installed:")
    print("   pip install PyMuPDF pdfplumber langchain-community")
    
    extractor = AdvancedPDFExtractor()
    extractor.process_all_pdfs()
