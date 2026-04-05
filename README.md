# 🔍 Repository Analysis Engine (RAE)

A high-performance, professional AI tool for real-time repository exploration and reasoning. Built on a modular architecture to provide deeper technical insights than standard assistants.

## 🛠️ Tech Stack
- **Python 3.12**
- **Streamlit**: Advanced Interface
- **Llama 3 (NVIDIA NIM)**: Reasoning Engine
- **GitHub API**: Core Exploration
- **RAG (Retrieval-Augmented Generation)**: Contextual Indexing

## 🚀 Key Features
- **Parallel File Fetching**: Concurrent API calls for rapid repository indexing.
- **RAG Architecture**: Token-aware chunking and keyword retrieval for high context accuracy.
- **Real-time Streaming**: Instant response generation using Llama 3 models.
- **Professional Minimalist UI**: IDE-inspired dark theme with monospaced typography.

## 📦 Installation
```bash
pip install -r requirements.txt
```

## ⚙️ Configuration
Create a `.env` file with the following keys:
```env
GITHUB_TOKEN=your_token
LLAMA_API_KEY=your_key
BASE_URL=https://integrate.api.nvidia.com/v1
MODEL_NAME=meta/llama-3.3-70b-instruct
```

## 🏗️ Usage
```bash
streamlit run app.py
```
Paste a public GitHub URL in the input field to begin analysis.

---
*Engineered for high-performance codebase analysis and reasoning.*
