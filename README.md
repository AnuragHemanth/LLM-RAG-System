<div align="center">

# 🤖 BULLM2: Multi-Domain Local RAG System

*Business Intelligence + Women's Health AI Assistant*

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-brightgreen.svg)](https://www.python.org/)
[![React](https://img.shields.io/badge/react-18.2.0-61dafb.svg)](https://reactjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104.0-009688.svg)](https://fastapi.tiangolo.com/)

[🚀 Quick Start](#-quick-start) •
[📖 Features](#-features) •
[🏗️ Architecture](#️-architecture) •
[📱 Usage](#-usage) •
[🤝 Contributing](#-contributing)

</div>

---

## 🌟 Overview

BULLM2 is a **multi-domain Retrieval-Augmented Generation (RAG) system** running entirely locally.  
No cloud dependencies, no API keys — just **secure, private, and fast local AI**.

### 🎯 Key Highlights

- 🏢 **Business Intelligence**: Digibull AI company data RAG system  
- 🏥 **Women's Health Assistant**: SHE Bot with medical guidance  
- 🛡️ **Safety-First Design**: Prompt filtering & emergency detection  
- ⚡ **Easy Setup**: Simple installation process  
- 💻 **CPU-Only**: Runs on standard laptops  

---

## 🚀 Features

- 🧠 **Dual LLM Experts**:  
  - Gemma3:4B → Business intelligence  
  - Gemma2:2B → Women's health  
- 🛡️ **Advanced Safety**: Emergency detection, prompt filtering, professional recommendations  
- 🌐 **Modern Architecture**: FastAPI backend, React frontend, ChromaDB vector search  

---

## 📁 Project Structure

BULLM2/
├── frontend/vite-project/ # React + Vite frontend
├── backend/
│ ├── app/ # FastAPI application
│ ├── data/ # ChromaDB storage
│ └── requirements.txt
└── README.md

text

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10+ 
- Node.js 16+
- Ollama

### 💻 Setup

**Backend**
cd backend
python -m venv venv

Windows
venv\Scripts\activate

Linux/Mac
source venv/bin/activate
pip install -r requirements.txt

text

**Start Ollama local server:**
ollama serve
ollama pull gemma3:4b
ollama pull gemma2:2b
ollama pull nomic-embed-text

text

**Start FastAPI:**
cd app
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000

text

**Frontend**
cd frontend/vite-project
npm install
npm run dev

text

**Access:**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000

---

## 📱 Usage

### Business Intelligence
Ask about company services, CRM, business processes.

**Example:**
> "What services does Digibull AI offer?"

### Women's Health Assistant
Ask about pregnancy care, newborn care, mental health.

**Example:**
> "What should I know about pregnancy care?"

---

## 🏗️ Architecture

User → React UI → FastAPI → Ollama LLM → ChromaDB → Response

text

- **Frontend**: React + Vite, responsive UI
- **Backend**: FastAPI, async request handling
- **LLM Engine**: Ollama local models
- **Vector Store**: ChromaDB

---

## 📚 API Endpoints

**GET /health** → Check backend health

**POST /ask** → Query LLM
{
"question": "Your question here",
"llm_type": "company" | "women_empowerment",
"max_tokens": 512
}

text

**POST /upload** → Upload PDF for RAG context

**GET /llms** → List available LLMs

---

## 🔧 Configuration

### Environment Variables
OLLAMA_HOST=http://localhost:11434
CHROMADB_HOST=http://localhost:8001
FASTAPI_HOST=0.0.0.0
FASTAPI_PORT=8000
VITE_API_URL=http://localhost:8000

text

### Models
COMPANY_LLM="gemma3:4b"
HEALTH_LLM="gemma2:2b"
EMBEDDING_MODEL="nomic-embed-text"

text

---

## 🐛 Troubleshooting

- **Ollama not responding** → `ollama serve` or restart service
- **ChromaDB connection failed** → Check service status and restart if needed
- **Frontend build fails** → Remove `node_modules` & reinstall

---

## 🤝 Contributing

1. Fork the repository
2. Create a branch: `git checkout -b feature-name`
3. Commit: `git commit -m 'Add feature'`
4. Push: `git push origin feature-name`
5. Open a Pull Request

---

## 👥 Team BULLM2

- **Charan N**
- **Shreyas N**
- **Chaithanya K**  
- **Hemanth M**

---

## 🙏 Acknowledgments

- [Ollama](https://ollama.ai/) – Local LLM runtime
- [LangChain](https://langchain.com/) – RAG framework
- [FastAPI](https://fastapi.tiangolo.com/) – Backend framework
- [React](https://reactjs.org/) – Frontend framework

---

## 📜 License

MIT License – see [LICENSE](LICENSE)

---

<div align="center">

**⭐ Star this repo if BULLM2 helped you! ⭐**

</div>
