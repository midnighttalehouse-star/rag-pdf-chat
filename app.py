import os
import tempfile

import streamlit as st
from dotenv import load_dotenv

load_dotenv()
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.embeddings import FastEmbedEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_openai import ChatOpenAI
from langchain_text_splitters import RecursiveCharacterTextSplitter

st.title("Chat with your PDF (RAG)")

OPENROUTER_MODEL = os.environ.get("OPENROUTER_MODEL", "openai/gpt-4o-mini")

if not os.environ.get("OPENROUTER_API_KEY"):
    st.warning("Set the OPENROUTER_API_KEY environment variable before asking questions.")

file = st.file_uploader("Upload a PDF", type="pdf")

PROMPT = ChatPromptTemplate.from_template(
    "Answer the question using only the context below.\n\n"
    "Context:\n{context}\n\nQuestion: {question}"
)


def format_docs(docs):
    return "\n\n".join(d.page_content for d in docs)


if file:
    with st.spinner("Indexing document..."):
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            tmp.write(file.read())
            tmp_path = tmp.name

        docs = PyPDFLoader(tmp_path).load()
        os.remove(tmp_path)

        chunks = RecursiveCharacterTextSplitter(
            chunk_size=1000, chunk_overlap=150
        ).split_documents(docs)

        # embeddings (local, free) -> vector database (Chroma)
        db = Chroma.from_documents(chunks, FastEmbedEmbeddings())
        retriever = db.as_retriever(search_kwargs={"k": 4})

        llm = ChatOpenAI(
            model=OPENROUTER_MODEL,
            base_url="https://openrouter.ai/api/v1",
            api_key=os.environ.get("OPENROUTER_API_KEY"),
            max_tokens=512,
        )

        chain = (
            {"context": retriever | format_docs, "question": RunnablePassthrough()}
            | PROMPT
            | llm
            | StrOutputParser()
        )

    st.success(f"Indexed {len(chunks)} chunks from {len(docs)} page(s).")

    question = st.text_input("Ask a question about the document:")
    if question:
        with st.spinner("Thinking..."):
            st.write(chain.invoke(question))
