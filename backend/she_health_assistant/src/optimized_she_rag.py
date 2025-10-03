"""Optimized RAG system for SHE Health Assistant with 30 PDFs."""

from langchain_ollama import OllamaLLM
from langchain.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

class OptimizedHealthRAG:
    def __init__(self):
        # Use Gemma 2 9B for optimal health performance
        self.llm = OllamaLLM(
            model="gemma2:2b",
            temperature=0.8,  # Conservative for health advice
        )
        
        self.health_prompt = PromptTemplate(
            input_variables=["context", "question", "language"],
            template="""You are SHE (Safe Health for Every Woman), specialized in women's health, pregnancy, and newborn care.

Medical Knowledge Base Context:
{context}

User Question: {question}
Detected Language: {language}

Instructions:
- Base your response ONLY on the provided medical context
- Be caring and supportive in your tone
- For serious symptoms, always recommend seeing a healthcare provider
- If emergency symptoms are mentioned, advise calling emergency services immediately
- Keep responses practical and actionable
- If context is insufficient, say so and recommend professional consultation

Response:"""
        )
    
    def setup_rag_chain(self, vectorstore):
        """Setup RAG chain optimized for health queries."""
        # Retrieve more chunks for comprehensive health advice
        retriever = vectorstore.as_retriever(
            search_type="similarity",
            search_kwargs={
                "k": 7,  # Get more context for health queries
            }
        )
        
        def format_health_context(docs):
            """Format documents with health-specific context."""
            context_parts = []
            sources = set()
            
            for doc in docs:
                category = doc.metadata.get('category', 'general')
                source = doc.metadata.get('source', 'unknown')
                
                context_parts.append(f"[{category.upper()}] {doc.page_content}")
                sources.add(source)
            
            formatted_context = "\n\n---\n\n".join(context_parts)
            source_list = ", ".join(list(sources)[:3])  # Max 3 sources
            
            return f"Sources: {source_list}\n\n{formatted_context}"
        
        # Create optimized RAG chain
        self.rag_chain = (
            {
                "context": retriever | format_health_context,
                "question": RunnablePassthrough(),
                "language": lambda x: "english"  # Default, can be enhanced
            }
            | self.health_prompt
            | self.llm
            | StrOutputParser()
        )
        
        return self.rag_chain
    
    def ask_health_question(self, question: str) -> dict:
        """Process health question and return detailed response."""
        try:
            response = self.rag_chain.invoke(question)
            
            return {
                "answer": response.strip(),
                "model": "gemma2:2b",
                "status": "success"
            }
        except Exception as e:
            return {
                "answer": f"I'm sorry, I encountered an error processing your question. Please try again or consult a healthcare professional.",
                "model": "gemma2:2b",
                "status": "error",
                "error": str(e)
            }

# Usage
if __name__ == "__main__":
    health_rag = OptimizedHealthRAG()
    # health_rag.setup_rag_chain(your_vectorstore)
    print("SHE Health Assistant with Gemma 2 2B ready!")
