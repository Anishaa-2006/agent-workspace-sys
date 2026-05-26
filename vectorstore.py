from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings


def get_embeddings():
    return HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )


def create_vector_store(chunks):
    # Convert text → embeddings
    embeddings = get_embeddings()

    # Build FAISS index
    vector_db = FAISS.from_documents(chunks, embeddings)

    # Save locally
    vector_db.save_local("vectorstore")

    print("Vector DB created and saved!")

    return vector_db


def load_vector_store():
    embeddings = get_embeddings()

    return FAISS.load_local(
        "vectorstore",
        embeddings,
        allow_dangerous_deserialization=True
    )