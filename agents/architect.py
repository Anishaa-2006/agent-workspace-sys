# agents/architect.py
import os
import time  # 🆕 Ensure time is imported

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate

def architect_node(state: dict) -> dict:
    print("\n--- RUNNING ARCHITECT AGENT (LLM) ---")
    time.sleep(5)  # 🆕 Add the 5-second breathing room
    
    llm = ChatGroq(
        model="llama-3.3-70b-versatile",  # 🚀 Keep on 70B
        api_key=os.getenv("GROQ_API_KEY")
    )
    
    prompt = ChatPromptTemplate.from_template("""
    You are an expert Software Architect AI. Your job is to define a robust, production-grade file architecture and tech stack distribution based on a product plan.
    
    Product Plan:
    {plan}
    
    Define the complete file structure required to build this feature cleanly. 
    List out all necessary modular file paths (e.g., components, utilities, styling layers) and explicitly summarize what each file's exact responsibility will be.
    """)
    
    chain = prompt | llm
    response = chain.invoke({"plan": state["plan"]})
    
    return {
        "architecture": response.content,
        "logs": state.get("logs", []) + ["Architect detailed technical file layouts."]
    }