"""RAG: file -> text -> chunks -> Gemini embeddings -> FAISS."""
import io

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader


def load_file(name: str, data: bytes) -> list[Document]:
    if name.lower().endswith(".pdf"):
        pages = PdfReader(io.BytesIO(data)).pages
        return [
            Document(page_content=p.extract_text() or "", metadata={"source": name, "page": i})
            for i, p in enumerate(pages, 1)
        ]
    text = data.decode("utf-8", errors="ignore")
    return [Document(page_content=text, metadata={"source": name, "page": 1})]


def split_docs(docs: list[Document]) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
    return splitter.split_documents(docs)


def build_index(files: list[tuple[str, bytes]], api_key: str) -> tuple[FAISS, int]:
    docs = [d for name, data in files for d in load_file(name, data)]
    chunks = split_docs(docs)
    if not chunks:
        raise ValueError("No text found. Scanned (image-only) PDFs are not supported.")
    embeddings = GoogleGenerativeAIEmbeddings(
        model="models/gemini-embedding-001", google_api_key=api_key
    )
    return FAISS.from_documents(chunks, embeddings), len(chunks)
