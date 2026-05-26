from vectorstore import load_vector_store
from langchain_groq import ChatGroq

llm = ChatGroq(
    api_key="GROQ_API_KEY",
    model="llama-3.3-70b-versatile"
)
    


def ask_question(query):
    db = load_vector_store()

    docs = db.similarity_search(query, k=5)

    context = "\n\n".join([d.page_content for d in docs])

    prompt = f"""
You are an expert AI assistant.

Use ONLY the context below to answer.

Context:
{context}

Question:
{query}

Rules:
- Give a clean explanation
- Do NOT just repeat chunks
- Combine information properly
"""

    response = llm.invoke(prompt)

    print("\n🤖 FINAL ANSWER:\n")
    print(response.content)


if __name__ == "__main__":
    print("RAG CHATBOT READY 🔥")

    while True:
        q = input("\nAsk something (or exit): ")

        if q.lower() == "exit":
            break

        ask_question(q)