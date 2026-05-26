from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from vectorstore import create_vector_store
import os

DATA_PATH = r"D:\RAG-SYS\data\docs"


def load_documents():
    documents = []

    for file in os.listdir(DATA_PATH):
        file_path = os.path.join(DATA_PATH, file)

        if file.endswith(".pdf"):
            loader = PyPDFLoader(file_path)
            documents.extend(loader.load())

        elif file.endswith(".txt"):
            loader = TextLoader(file_path, encoding="utf-8")
            documents.extend(loader.load())

    return documents


def split_documents(documents):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100
    )

    return splitter.split_documents(documents)


if __name__ == "__main__":
    print("Loading documents...")

    docs = load_documents()

    if len(docs) == 0:
        print("❌ No documents found in data/docs")
        exit()

    chunks = split_documents(docs)

    print("Total documents:", len(docs))
    print("Total chunks:", len(chunks))

    print("\nCreating vector database...")

    create_vector_store(chunks)

    print("✅ Done! Vector DB saved in /vectorstore")