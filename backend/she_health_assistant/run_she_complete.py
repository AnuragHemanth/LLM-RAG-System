"""SHE Health Assistant - Pure Python Terminal Version (No Streamlit)"""

import json
import time
import sys
import os
from pathlib import Path
from typing import Dict, List

# LangChain imports
from langchain_ollama import OllamaLLM, OllamaEmbeddings
from langchain_chroma import Chroma
from langchain.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

# ANSI color codes for terminal
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

class SHEHealthAssistant:
    def __init__(self):
        self.llm_model = "gemma2:2b"
        self.embed_model = "nomic-embed-text"
        self.persist_dir = "data/chroma_db"
        self.collection_name = "she_health_docs"
        
        # Initialize components
        self.llm = None
        self.embedder = None
        self.vectorstore = None
        self.rag_chain = None
        self.is_ready = False
        self.messages = []
    
    def print_colored(self, text: str, color: str = Colors.OKGREEN):
        """Print colored text to terminal."""
        print(f"{color}{text}{Colors.ENDC}")
    
    def print_header(self, text: str):
        """Print header with formatting."""
        print("\n" + "="*60)
        self.print_colored(f"👩‍⚕️ {text}", Colors.HEADER + Colors.BOLD)
        print("="*60 + "\n")
    
    def initialize_system(self):
        """Initialize the complete SHE system."""
        try:
            # Initialize LLM
            self.print_colored("🤖 Initializing Gemma 2:2B...", Colors.OKCYAN)
            self.llm = OllamaLLM(model=self.llm_model, temperature=0.3)
            
            # Initialize embedder
            self.print_colored("🔮 Loading embedding model...", Colors.OKCYAN)
            self.embedder = OllamaEmbeddings(model=self.embed_model)
            
            # Load vector store
            self.print_colored("📚 Loading health knowledge base...", Colors.OKCYAN)
            self.vectorstore = Chroma(
                collection_name=self.collection_name,
                persist_directory=self.persist_dir,
                embedding_function=self.embedder
            )
            
            # Setup RAG chain
            self.print_colored("🔗 Setting up RAG system...", Colors.OKCYAN)
            self.setup_rag_chain()
            
            self.is_ready = True
            self.print_colored("✅ SHE Health Assistant is ready!", Colors.OKGREEN)
            return True
            
        except Exception as e:
            self.print_colored(f"❌ Error initializing system: {e}", Colors.FAIL)
            return False
    
    def setup_rag_chain(self):
        """Setup the RAG chain for health queries."""
        
        health_prompt = PromptTemplate(
            input_variables=["context", "question"],
            template="""You are SHE (Safe Health for Every Woman), an AI health assistant specializing in women's health, pregnancy care, and newborn care.

Context from health documents:
{context}

Question: {question}

Instructions:
- Provide helpful health information based ONLY on the provided context
- Be compassionate and supportive in your response
- Answer in clear, easy to understand language
- For serious symptoms, always recommend seeing a healthcare professional immediately
- For emergencies, advise calling emergency services (108 in India)
- If you don't have enough information, say so and recommend professional consultation
- Keep responses clear, actionable and well-structured
- Be culturally sensitive and respectful

Response:"""
        )
        
        def format_docs(docs):
            """Format retrieved documents with categories."""
            formatted_parts = []
            for doc in docs:
                category = doc.metadata.get('category', 'general')
                content = doc.page_content
                formatted_parts.append(f"[{category.upper()}]: {content}")
            return "\n\n".join(formatted_parts)
        
        # Create retriever
        retriever = self.vectorstore.as_retriever(
            search_type="similarity",
            search_kwargs={"k": 5}
        )
        
        # Create RAG chain
        self.rag_chain = (
            {"context": retriever | format_docs, "question": RunnablePassthrough()}
            | health_prompt
            | self.llm
            | StrOutputParser()
        )
    
    def ask_question(self, question: str) -> Dict[str, str]:
        """Process a health question."""
        if not self.is_ready:
            return {
                "answer": "System is not ready. Please wait for initialization.",
                "status": "not_ready"
            }
        
        try:
            # Check for emergency keywords
            emergency_keywords = [
                'emergency', 'urgent', 'severe bleeding', 'unconscious', 
                'can\'t breathe', 'chest pain', 'severe pain'
            ]
            
            question_lower = question.lower()
            if any(keyword in question_lower for keyword in emergency_keywords):
                emergency_response = """
🚨 MEDICAL EMERGENCY DETECTED 🚨

If this is a medical emergency:
1. Call 108 immediately (Emergency services in India)
2. Go to the nearest hospital
3. Contact your doctor

For women-specific emergencies:
- Women's Helpline: 181
- Maternity Emergency: 104

Please seek immediate professional medical help.
                """
                
                return {
                    "answer": emergency_response,
                    "status": "emergency"
                }
            
            # Process normal question
            response = self.rag_chain.invoke(question)
            
            return {
                "answer": response.strip(),
                "status": "success"
            }
            
        except Exception as e:
            return {
                "answer": f"I'm sorry, I encountered an error: {str(e)}. Please try rephrasing your question or consult a healthcare professional.",
                "status": "error"
            }
    
    def display_welcome(self):
        """Display welcome message and sample questions."""
        self.print_header("SHE - Safe Health for Every Woman")
        
        print("Welcome! I'm here to help with women's health, pregnancy care, and newborn guidance.")
        print("\nSample questions you can ask:")
        print("1. 🤰 What are important things to know about pregnancy care?")
        print("2. 🍼 How do I take care of a newborn baby?")
        print("3. 🧠 How to manage stress and anxiety during pregnancy?")
        print("4. 🤱 What should I know about breastfeeding?")
        print("5. 🥗 What is healthy nutrition during pregnancy?")
        print("6. 🆘 What are important emergency contact numbers for women's health?")
        print("\nType 'help' for more options or 'quit' to exit.")
        print("-" * 60)
    
    def display_help(self):
        """Display help information."""
        print("\n" + "="*40 + " HELP " + "="*40)
        print("Available commands:")
        print("• 'help' - Show this help message")
        print("• 'clear' - Clear chat history")
        print("• 'history' - Show conversation history")
        print("• 'about' - About SHE Health Assistant")
        print("• 'quit' or 'exit' - Exit the program")
        print("\nI can help you with:")
        print("• 🤰 Pregnancy care and guidance")
        print("• 🍼 Newborn and baby care")
        print("• 🧠 Mental health support")
        print("• 🥗 Nutrition advice")
        print("• 🆘 Emergency information")
        print("• 🤱 Breastfeeding support")
        print("="*86)
    
    def display_about(self):
        """Display about information."""
        print("\n" + "="*40 + " ABOUT " + "="*40)
        print("SHE (Safe Health for Every Woman)")
        print("AI Health Assistant specialized in women's health")
        print("\nFeatures:")
        print("• Based on 30+ health documents and medical guides")
        print("• Provides evidence-based health information")
        print("• Emergency detection and guidance")
        print("• Culturally sensitive responses")
        print("\n⚠️ Important:")
        print("• Always consult healthcare professionals for serious concerns")
        print("• For emergencies, call 108 immediately")
        print("• This AI provides information, not medical diagnosis")
        print("="*86)
    
    def display_chat_history(self):
        """Display conversation history."""
        if not self.messages:
            self.print_colored("No conversation history yet.", Colors.WARNING)
            return
        
        print("\n" + "="*40 + " CHAT HISTORY " + "="*40)
        for i, message in enumerate(self.messages, 1):
            if message["role"] == "user":
                self.print_colored(f"[{i}] You: {message['content']}", Colors.OKBLUE)
            else:
                response_preview = message['content'][:100] + "..." if len(message['content']) > 100 else message['content']
                self.print_colored(f"[{i}] SHE: {response_preview}", Colors.OKGREEN)
        print("="*86)
    
    def clear_history(self):
        """Clear conversation history."""
        self.messages = []
        self.print_colored("✅ Conversation history cleared.", Colors.OKGREEN)
    
    def format_response(self, response: str, is_emergency: bool = False) -> str:
        """Format response for terminal display."""
        lines = response.split('\n')
        formatted_lines = []
        
        for line in lines:
            if line.strip():
                # Wrap long lines
                if len(line) > 80:
                    words = line.split()
                    current_line = ""
                    for word in words:
                        if len(current_line + word + " ") <= 80:
                            current_line += word + " "
                        else:
                            if current_line:
                                formatted_lines.append(current_line.strip())
                            current_line = word + " "
                    if current_line:
                        formatted_lines.append(current_line.strip())
                else:
                    formatted_lines.append(line)
            else:
                formatted_lines.append("")
        
        return '\n'.join(formatted_lines)
    
    def run_interactive_session(self):
        """Run interactive chat session."""
        if not self.initialize_system():
            return
        
        self.display_welcome()
        
        while True:
            try:
                # Get user input
                print()
                user_input = input("💬 You: ").strip()
                
                if not user_input:
                    continue
                
                # Handle commands
                if user_input.lower() in ['quit', 'exit', 'q']:
                    self.print_colored("\n👋 Thank you for using SHE Health Assistant. Stay healthy!", Colors.OKCYAN)
                    break
                elif user_input.lower() == 'help':
                    self.display_help()
                    continue
                elif user_input.lower() == 'clear':
                    self.clear_history()
                    continue
                elif user_input.lower() == 'history':
                    self.display_chat_history()
                    continue
                elif user_input.lower() == 'about':
                    self.display_about()
                    continue
                
                # Add user message to history
                self.messages.append({
                    "role": "user",
                    "content": user_input
                })
                
                # Show thinking indicator
                self.print_colored("🤔 SHE is thinking...", Colors.WARNING)
                
                # Get response
                response = self.ask_question(user_input)
                
                # Clear thinking indicator (move cursor up and clear line)
                print("\033[F\033[K", end="")
                
                # Display response
                if response["status"] == "emergency":
                    self.print_colored("🚨 SHE (EMERGENCY):", Colors.FAIL + Colors.BOLD)
                    self.print_colored(self.format_response(response["answer"], True), Colors.FAIL)
                elif response["status"] == "error":
                    self.print_colored("❌ SHE (ERROR):", Colors.FAIL)
                    self.print_colored(self.format_response(response["answer"]), Colors.WARNING)
                else:
                    self.print_colored("👩‍⚕️ SHE:", Colors.OKGREEN + Colors.BOLD)
                    print(self.format_response(response["answer"]))
                
                # Add assistant message to history
                self.messages.append({
                    "role": "assistant",
                    "content": response["answer"],
                    "status": response["status"]
                })
                
                print("-" * 60)
                
            except KeyboardInterrupt:
                self.print_colored("\n\n👋 Goodbye! Stay healthy!", Colors.OKCYAN)
                break
            except EOFError:
                self.print_colored("\n\n👋 Goodbye! Stay healthy!", Colors.OKCYAN)
                break
            except Exception as e:
                self.print_colored(f"\n❌ Unexpected error: {e}", Colors.FAIL)
                continue

def main():
    """Main function to run SHE Health Assistant."""
    try:
        # Check if required directories exist
        if not Path("data/chroma_db").exists():
            print(f"{Colors.FAIL}❌ Error: Health knowledge base not found at 'data/chroma_db'{Colors.ENDC}")
            print(f"{Colors.WARNING}Please ensure you have run the data processing scripts first.{Colors.ENDC}")
            return
        
        # Create and run assistant
        assistant = SHEHealthAssistant()
        assistant.run_interactive_session()
        
    except KeyboardInterrupt:
        print(f"\n{Colors.OKCYAN}👋 Goodbye!{Colors.ENDC}")
    except Exception as e:
        print(f"{Colors.FAIL}❌ Fatal error: {e}{Colors.ENDC}")

if __name__ == "__main__":
    main()
