# 🤖 Abrar AI – Personal RAG Assistant

<p align="center">
  **An AI-powered digital portfolio that tells my professional story through intelligent conversations.**
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11-blue?logo=python" />
  <img src="https://img.shields.io/badge/Flask-Backend-black?logo=flask" />
  <img src="https://img.shields.io/badge/Google%20Gemini-AI-4285F4?logo=google" />
  <img src="https://img.shields.io/badge/ChromaDB-Vector%20Database-green" />
  <img src="https://img.shields.io/badge/RAG-Powered-purple" />
</p>

## 📌 Overview

**Abrar AI – Personal RAG Assistant** is an intelligent AI-powered portfolio chatbot designed to help recruiters, hiring managers, developers, and visitors learn about my professional journey through natural conversations.

Instead of navigating multiple portfolio pages, visitors can simply ask questions about my education, technical skills, projects, certifications, achievements, internship experience, and career interests.

The assistant uses Retrieval-Augmented Generation (RAG) to retrieve relevant information from my verified personal knowledge base before generating responses.

## 🎯 Project Objectives

- Build an interactive AI-powered personal portfolio.
- Implement Retrieval-Augmented Generation (RAG).
- Integrate Google Gemini for AI-powered responses and embeddings.
- Store and retrieve knowledge using ChromaDB.
- Explore AI agent orchestration using CrewAI.
- Develop a responsive chatbot interface.
- Minimize hallucinations through grounded responses.

## ✨ Key Features

- 💬 Natural-language conversations.
- 🧠 Retrieval-Augmented Generation.
- 🔍 Semantic search using vector embeddings.
- 📚 Personal knowledge-base integration.
- 🎓 Education and certification information.
- 💻 Technical skills and project information.
- 🏆 Achievements and professional experience.
- 🔗 Contact and professional profile links.
- 🛡️ Grounded answers with graceful handling of unknown information.
- 📱 Responsive user interface.

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Backend | Flask, Flask-CORS |
| LLM | Google Gemini |
| AI Agents | CrewAI |
| RAG Framework | Custom RAG Pipeline |
| Vector Database | ChromaDB |
| Embeddings | Gemini Embedding Model |
| Frontend | HTML, CSS, JavaScript, Bootstrap |
| Data Processing | NumPy, Pandas |
| Environment | Python Virtual Environment, python-dotenv |
| Testing | Pytest |

## 🏗️ System Architecture

```text
                 USER / VISITOR
                       |
                       v
              CHATBOT INTERFACE
                       |
                       v
                 FLASK API
                       |
                       v
                 RAG PIPELINE
                       |
             +---------+---------+
             |                   |
             v                   v
       USER QUESTION       KNOWLEDGE BASE
             |                   |
             v                   v
       QUERY EMBEDDING     DOCUMENT CHUNKS
             |                   |
             v                   v
       CHROMADB VECTOR SEARCH
             |
             v
       RELEVANT CONTEXT
             |
             v
        GOOGLE GEMINI
             |
             v
       GROUNDED RESPONSE
             |
             v
        USER / VISITOR
```

## 📂 Project Structure

```text
Abrar-AI-Personal-RAG-Assistant/
│
├── app.py
├── config.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
│
├── knowledge_base/
│   ├── personal_profile.md
│   ├── education.md
│   ├── skills.md
│   ├── projects.md
│   ├── achievements.md
│   ├── experience.md
│   └── certifications.md
│
├── src/
│   ├── agents/
│   │   ├── profile_agent.py
│   │   └── research_agent.py
│   │
│   ├── rag/
│   │   ├── document_loader.py
│   │   ├── text_splitter.py
│   │   ├── embedding_manager.py
│   │   ├── retriever.py
│   │   └── rag_pipeline.py
│   │
│   ├── database/
│   │   └── vector_store.py
│   │
│   └── utils/
│       └── helpers.py
│
├── templates/
│   └── index.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   ├── chat.js
│   │   └── charts.js
│   └── images/
│
├── tests/
│   ├── test_retriever.py
│   └── test_rag_pipeline.py
│
├── chroma_db/
│
└── logs/
```

*Note: Some folders and files are generated automatically or populated during development.*

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/MohammadAbrarAlam/Abrar-AI-Personal-RAG-Assistant.git
cd Abrar-AI-Personal-RAG-Assistant
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root and add:

```env
FLASK_DEBUG=True
SECRET_KEY=your_generated_secret_key
GEMINI_API_KEY=your_gemini_api_key
```

Get your Gemini API key from:

https://aistudio.google.com/apikey

Never publish your `.env` file or API key.

### 5. Build the knowledge base

Build the vector index before starting the application. From the project root:

```bash
python -m src.rag.rag_pipeline
```

Choose option `1` when prompted. This sends knowledge-base text to Gemini to
generate embeddings, so only include information you are comfortable processing
with that service. Rebuild the index after changing files in `knowledge_base/`.

### 6. Run the application

```bash
python app.py
```

Open your browser:

```text
http://127.0.0.1:5000
```

For Render, use `gunicorn app:app` as the start command. Gunicorn loads
`gunicorn.conf.py` from the repository root, where the worker timeout is set to
120 seconds. Gemini generation requests time out after 90 seconds with retries
disabled, leaving Flask time to return a JSON error instead of Gunicorn killing
the worker and closing the response.

## 🧪 Example Questions

Visitors will be able to ask questions such as:

- Who is Mohammad Abrar Alam?
- Tell me about his educational background.
- What programming languages does he know?
- What projects has he developed?
- Tell me about his Data Analyst internship.
- What certifications and achievements does he have?
- What are his career interests?
- How can I contact him?

## 🔐 Accuracy and Responsible AI

The assistant is designed to:

- Retrieve information from verified personal documents.
- Avoid inventing qualifications, skills, or achievements.
- Acknowledge when information is unavailable.
- Use relevant retrieved context when generating responses.
- Protect API credentials using environment variables.

## 🚀 Future Enhancements

- [ ] Complete end-to-end RAG pipeline.
- [ ] Gemini embedding integration.
- [ ] ChromaDB persistent storage.
- [ ] CrewAI agent orchestration.
- [ ] Source-grounded responses.
- [ ] Chat history and conversation memory.
- [ ] Interactive portfolio analytics.
- [ ] Deployment using Render.
- [ ] Automated testing and CI/CD.

## 👨‍💻 About Me

**Mohammad Abrar Alam**

B.Tech Computer Science and Engineering graduate interested in Data Analytics, Generative AI, Agentic AI, Python Development, and intelligent automation.

I enjoy building practical technology solutions that combine data, AI, and automation to solve real-world problems.

- **LinkedIn:** https://www.linkedin.com/in/abraralam2004
- **GitHub:** https://github.com/MohammadAbrarAlam
- **Portfolio:** https://portfolio-k2kf.onrender.com

## ⭐ Support

If you find this project interesting, consider giving the repository a star ⭐ on GitHub.

---

<p align="center">
  **Built with curiosity, creativity, and a passion for Artificial Intelligence.**
</p>
