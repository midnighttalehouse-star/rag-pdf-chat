"""Core RAG pipeline: PDF -> chunks -> local embeddings -> Chroma -> OpenRouter LLM."""

import os
import tempfile
import uuid

from langchain_community.document_loaders import PyPDFLoader
from langchain_community.embeddings import FastEmbedEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_openai import ChatOpenAI
from langchain_text_splitters import RecursiveCharacterTextSplitter

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
DEFAULT_MODEL = "openai/gpt-4o-mini"

_PROMPT = ChatPromptTemplate.from_template(
    "Answer the question using only the context below. "
    "If the answer isn't in the context, say you don't know.\n\n"
    "Context:\n{context}\n\nQuestion: {question}"
)

_embeddings = None


def _get_embeddings():
    # FastEmbed loads/downloads its ONNX model on first use; reuse across sessions.
    global _embeddings
    if _embeddings is None:
        _embeddings = FastEmbedEmbeddings()
    return _embeddings


def _format_docs(docs):
    return "\n\n".join(d.page_content for d in docs)


class RagSession:
    """One indexed document + chat chain, ready to answer questions."""

    def __init__(self, pdf_bytes: bytes, api_key: str, model: str = DEFAULT_MODEL):
        tmp_path = os.path.join(tempfile.gettempdir(), f"rag_{uuid.uuid4().hex}.pdf")
        with open(tmp_path, "wb") as f:
            f.write(pdf_bytes)
        try:
            docs = PyPDFLoader(tmp_path).load()
        finally:
            os.remove(tmp_path)

        self.chunks = RecursiveCharacterTextSplitter(
            chunk_size=1000, chunk_overlap=150
        ).split_documents(docs)
        self.page_count = len(docs)

        db = Chroma.from_documents(self.chunks, _get_embeddings())
        retriever = db.as_retriever(search_kwargs={"k": 4})

        llm = ChatOpenAI(
            model=model,
            base_url=OPENROUTER_BASE_URL,
            api_key=api_key,
            max_tokens=512,
        )

        self.chain = (
            {"context": retriever | _format_docs, "question": RunnablePassthrough()}
            | _PROMPT
            | llm
            | StrOutputParser()
        )

    def ask(self, question: str) -> str:
        return self.chain.invoke(question)
