"""Fixed version - Convert extracted PDF data into chunks with better text cleaning."""

import os
import json
import re
import unicodedata
from pathlib import Path
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document

class HealthDataChunker:
    def __init__(self, processed_dir="data/processed", output_dir="data/processed"):
        self.processed_dir = Path(processed_dir)
        self.output_dir = Path(output_dir)
        self.chunks_dir = self.output_dir / "chunks"
        
        # Create chunks directory
        self.chunks_dir.mkdir(parents=True, exist_ok=True)
        
        # Health-optimized chunking settings
        self.chunk_size = 500
        self.chunk_overlap = 100
        
        # Initialize text splitter
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            separators=["\n\n\n", "\n\n", "\n", ".", " ", ""],
            length_function=len,
        )
    
    def clean_xml_text(self, text: str) -> str:
        """Clean text to be XML/DOCX compatible."""
        if not text:
            return ""
        
        # Remove null bytes and control characters
        text = ''.join(char for char in text if ord(char) >= 32 or char in '\t\n\r')
        
        # Remove non-printable characters
        text = ''.join(char for char in text if unicodedata.category(char)[0] != 'C' or char in '\t\n\r')
        
        # Fix encoding issues
        try:
            text = text.encode('utf-8', errors='ignore').decode('utf-8')
        except:
            pass
        
        return text
    
    def clean_health_text(self, text: str) -> str:
        """Clean text specifically for health content."""
        # First, clean for XML compatibility
        text = self.clean_xml_text(text)
        
        # Remove extraction artifacts
        text = re.sub(r'SOURCE:.*?\n', '', text)
        text = re.sub(r'EXTRACTION METHOD:.*?\n', '', text)
        text = re.sub(r'={3,}', '', text)
        text = re.sub(r'#{3,}', '', text)
        
        # Fix common PDF extraction issues
        text = re.sub(r'([a-z])([A-Z])', r'\1 \2', text)
        text = re.sub(r'(\d+)([A-Za-z])', r'\1 \2', text)
        
        # Normalize whitespace
        text = re.sub(r'\s+', ' ', text)
        text = re.sub(r'\n\s*\n', '\n\n', text)
        
        # Remove very short lines (likely artifacts)
        lines = text.split('\n')
        cleaned_lines = [line for line in lines if len(line.strip()) > 3]
        
        return '\n'.join(cleaned_lines).strip()
    
    def categorize_health_content(self, text: str, filename: str = "") -> str:
        """Categorize health content based on keywords."""
        text_lower = text.lower()
        filename_lower = filename.lower()
        
        categories = {
            'pregnancy': [
                'pregnancy', 'pregnant', 'prenatal', 'antenatal', 'trimester', 
                'fetus', 'embryo', 'conception', 'gestation', 'labor', 'delivery',
                'childbirth', 'contractions', 'ultrasound', 'morning sickness'
            ],
            'postnatal_care': [
                'postnatal', 'postpartum', 'newborn', 'baby', 'infant', 'breastfeeding',
                'lactation', 'nursing', 'formula', 'vaccination', 'immunization',
                'baby care', 'infant care', 'cradle cap', 'colic'
            ],
            'mental_health': [
                'depression', 'anxiety', 'stress', 'mental health', 'mood', 'emotional',
                'postpartum depression', 'baby blues', 'therapy', 'counseling'
            ],
            'emergency_care': [
                'emergency', 'urgent', 'critical', 'severe', 'bleeding', 'pain',
                'fever', 'convulsion', 'seizure', 'unconscious', 'breathing'
            ],
            'nutrition': [
                'nutrition', 'diet', 'vitamins', 'minerals', 'folic acid', 'iron',
                'calcium', 'protein', 'healthy eating', 'food safety'
            ]
        }
        
        category_scores = {}
        for category, keywords in categories.items():
            score = sum(1 for keyword in keywords if keyword in text_lower or keyword in filename_lower)
            if score > 0:
                category_scores[category] = score
        
        return max(category_scores.keys(), key=lambda k: category_scores[k]) if category_scores else 'general_health'
    
    def chunk_extracted_data(self):
        """Chunk all extracted data from processed directory."""
        combined_file = self.processed_dir / "all_health_documents_combined.txt"
        
        if combined_file.exists():
            print(f"📄 Found combined file: {combined_file}")
            return self.chunk_combined_file(combined_file)
        else:
            print("📄 Combined file not found, looking for individual files...")
            return self.chunk_individual_files()
    
    def chunk_combined_file(self, combined_file):
        """Chunk the combined health documents file."""
        print(f"📖 Reading combined file...")
        
        try:
            with open(combined_file, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
        except Exception as e:
            print(f"❌ Error reading file: {e}")
            return []
        
        # Clean the content first
        content = self.clean_xml_text(content)
        
        print(f"📊 Total characters: {len(content):,}")
        print(f"📊 Total words: {len(content.split()):,}")
        
        # Split by document sections
        document_sections = re.split(r'#{10,}|={10,}', content)
        
        all_chunks = []
        
        for i, section in enumerate(document_sections):
            if len(section.strip()) < 100:
                continue
            
            # Clean the section
            cleaned_section = self.clean_health_text(section)
            
            if len(cleaned_section.strip()) < 50:
                continue
            
            # Extract filename if available
            filename_match = re.search(r'SOURCE:\s*([^\n]+)', section)
            filename = filename_match.group(1) if filename_match else f"section_{i}"
            
            # Categorize content
            category = self.categorize_health_content(cleaned_section, filename)
            
            # Create document
            doc = Document(
                page_content=cleaned_section,
                metadata={
                    'source': filename,
                    'category': category,
                    'document_type': 'health_guide',
                    'language': 'mixed',
                    'section_index': i
                }
            )
            
            # Split into chunks
            try:
                section_chunks = self.text_splitter.split_documents([doc])
                
                # Add chunk-specific metadata
                for j, chunk in enumerate(section_chunks):
                    # Clean chunk content again to be extra safe
                    chunk.page_content = self.clean_xml_text(chunk.page_content)
                    
                    chunk.metadata.update({
                        'chunk_index': j,
                        'total_chunks_in_section': len(section_chunks),
                        'chunk_id': f"chunk_{len(all_chunks) + j}"
                    })
                    all_chunks.append(chunk)
                
                print(f"✅ Processed {filename}: {len(section_chunks)} chunks")
                
            except Exception as e:
                print(f"❌ Error processing section {i}: {e}")
                continue
        
        print(f"🎉 Total chunks created: {len(all_chunks)}")
        return all_chunks
    
    def chunk_individual_files(self):
        """Chunk individual extracted text files."""
        text_files = list(self.processed_dir.glob("*_extracted.txt"))
        
        if not text_files:
            print("❌ No extracted text files found!")
            return []
        
        print(f"📄 Found {len(text_files)} individual text files")
        all_chunks = []
        
        for text_file in text_files:
            print(f"📖 Processing: {text_file.name}")
            
            try:
                with open(text_file, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                # Clean content
                content = self.clean_xml_text(content)
                cleaned_content = self.clean_health_text(content)
                
                if len(cleaned_content.strip()) < 50:
                    print(f"⚠️ Skipping {text_file.name} - too short")
                    continue
                
                # Categorize
                category = self.categorize_health_content(cleaned_content, text_file.name)
                
                # Create document
                doc = Document(
                    page_content=cleaned_content,
                    metadata={
                        'source': text_file.name,
                        'category': category,
                        'document_type': 'health_guide',
                        'language': 'mixed'
                    }
                )
                
                # Split into chunks
                file_chunks = self.text_splitter.split_documents([doc])
                
                # Add metadata and clean content
                for j, chunk in enumerate(file_chunks):
                    chunk.page_content = self.clean_xml_text(chunk.page_content)
                    chunk.metadata.update({
                        'chunk_index': j,
                        'total_chunks_in_file': len(file_chunks),
                        'chunk_id': f"chunk_{len(all_chunks) + j}"
                    })
                    all_chunks.append(chunk)
                
                print(f"✅ Created {len(file_chunks)} chunks from {text_file.name}")
                
            except Exception as e:
                print(f"❌ Error processing {text_file.name}: {e}")
                continue
        
        return all_chunks
    
    def save_chunks(self, chunks):
        """Save chunks in JSON format (skip DOCX to avoid XML errors)."""
        if not chunks:
            print("❌ No chunks to save!")
            return
        
        print(f"💾 Saving {len(chunks)} chunks...")
        
        # Save as JSON only (safer)
        json_dir = self.chunks_dir / "json"
        json_dir.mkdir(exist_ok=True)
        
        chunks_data = []
        category_counts = {}
        
        for i, chunk in enumerate(chunks):
            # Double-check text is clean
            clean_content = self.clean_xml_text(chunk.page_content)
            category = chunk.metadata.get('category', 'general')
            
            # Count categories
            category_counts[category] = category_counts.get(category, 0) + 1
            
            chunk_data = {
                'id': chunk.metadata.get('chunk_id', f'chunk_{i}'),
                'content': clean_content,
                'metadata': chunk.metadata,
                'word_count': len(clean_content.split()),
                'char_count': len(clean_content)
            }
            chunks_data.append(chunk_data)
        
        # Save all chunks as JSON
        with open(json_dir / "all_chunks.json", 'w', encoding='utf-8') as f:
            json.dump(chunks_data, f, indent=2, ensure_ascii=False)
        
        # Save summary
        summary = {
            'total_chunks': len(chunks),
            'total_words': sum(len(self.clean_xml_text(chunk.page_content).split()) for chunk in chunks),
            'total_characters': sum(len(self.clean_xml_text(chunk.page_content)) for chunk in chunks),
            'categories': category_counts,
            'chunk_size': self.chunk_size,
            'chunk_overlap': self.chunk_overlap,
            'files_processed': len(set(chunk.metadata.get('source', 'unknown') for chunk in chunks))
        }
        
        with open(self.chunks_dir / "chunking_summary.json", 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        
        # Save a simple text file for review
        with open(self.chunks_dir / "chunks_preview.txt", 'w', encoding='utf-8') as f:
            f.write("SHE Health Assistant - Document Chunks Preview\n")
            f.write("=" * 50 + "\n\n")
            
            for i, chunk in enumerate(chunks[:10]):  # First 10 chunks only
                category = chunk.metadata.get('category', 'general')
                source = chunk.metadata.get('source', 'unknown')
                content = self.clean_xml_text(chunk.page_content)
                
                f.write(f"Chunk {i+1} - {category.title()}\n")
                f.write(f"Source: {source}\n")
                f.write(f"Words: {len(content.split())}\n")
                f.write("-" * 30 + "\n")
                f.write(content[:300] + "..." if len(content) > 300 else content)
                f.write("\n" + "=" * 50 + "\n\n")
        
        # Print summary
        print(f"\n📊 CHUNKING SUMMARY:")
        print(f"   Total chunks: {summary['total_chunks']:,}")
        print(f"   Total words: {summary['total_words']:,}")
        print(f"   Files processed: {summary['files_processed']}")
        print(f"   Categories:")
        for category, count in category_counts.items():
            print(f"     - {category}: {count} chunks")
        
        print(f"\n💾 Files saved:")
        print(f"   📄 JSON: {json_dir}/all_chunks.json")
        print(f"   📄 Summary: {self.chunks_dir}/chunking_summary.json")
        print(f"   📄 Preview: {self.chunks_dir}/chunks_preview.txt")
        
        return chunks
    
    def run_chunking(self):
        """Run the complete chunking process."""
        print("🚀 Starting health data chunking...")
        
        chunks = self.chunk_extracted_data()
        
        if not chunks:
            print("❌ No chunks created!")
            return
        
        self.save_chunks(chunks)
        
        print("🎉 Chunking complete!")
        return chunks

# Run the chunking
if __name__ == "__main__":
    chunker = HealthDataChunker()
    chunks = chunker.run_chunking()
