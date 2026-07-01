# rag-pdf-chat

Chat with your PDFs — ask questions and get answers grounded in the document's actual content.

A minimal Retrieval-Augmented Generation (RAG) demo built with LangChain, local embeddings, Chroma (vector database), and Streamlit. The LLM is served via [OpenRouter](https://openrouter.ai) so it works with any OpenRouter-hosted model.

## How it works

1. Upload a PDF.
2. The document is split into overlapping chunks (`RecursiveCharacterTextSplitter`).
3. Each chunk is embedded locally (`FastEmbedEmbeddings`, no API key needed) and stored in a local Chroma vector database.
4. When you ask a question, the top-matching chunks are retrieved and passed to an LLM via OpenRouter to generate a grounded answer (LangChain LCEL chain).

## Setup

```bash
python -m venv venv
source venv/Scripts/activate   # Windows Git Bash
# venv\Scripts\activate        # Windows PowerShell/cmd
pip install -r requirements.txt
```

## Run

```bash
export OPENROUTER_API_KEY=sk-or-...      # Git Bash
# $env:OPENROUTER_API_KEY = "sk-or-..."  # PowerShell

streamlit run app.py
```

Optionally set `OPENROUTER_MODEL` to pick a different model (default: `openai/gpt-4o-mini`).

Then open the local URL Streamlit prints, upload a PDF, and start asking questions.

## Stack

- **LangChain** — orchestration (document loading, splitting, retrieval chain)
- **FastEmbed** — local, free embeddings (no API key)
- **OpenRouter** — LLM chat completion
- **Chroma** — vector database for similarity search
- **Streamlit** — UI
