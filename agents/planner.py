# agents/planner.py
import os
import time  # 🆕 Import time to handle rate limit pauses

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate

def planner_node(state: dict) -> dict:
    print("\n--- RUNNING PLANNER AGENT (LLM) ---")
    time.sleep(5)  # 🆕 Give the Groq API a 5-second breather before invocation
    
    # Initialize the Groq client with the upgraded 70B model
    llm = ChatGroq(
        model="llama-3.3-70b-versatile",  # 🚀 Upgraded to 70B for advanced SaaS logic planning
        api_key=os.getenv("GROQ_API_KEY")
    )
    
    prompt = ChatPromptTemplate.from_template("""
    You are an expert Project Planner AI. Your job is to break down a software feature request into clear engineering steps.
    
    User Request: {task}
    
    Provide a detailed breakdown covering:
    1. Functional UI elements required.
    2. Operational or mathematical logic needed.
    3. Suggested technology constraints.
    
    Be concise but thorough.
    """)
    
    chain = prompt | llm
    response = chain.invoke({"task": state["task"]})
    
    return {
        "plan": response.content,
        "logs": state.get("logs", []) + ["Planner generated formal feature blueprint."]
    }