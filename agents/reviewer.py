# agents/reviewer.py
import os
import json
import time  # 🆕 Import time to handle rate limit pauses
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate

def reviewer_node(state: dict) -> dict:
    print("\n🔍 --- RUNNING REVIEWER AGENT (LLM) ---")
    time.sleep(5)  # 🆕 Give the Groq API a 5-second breather before invocation
    
    llm = ChatGroq(
        model="llama-3.3-70b-versatile",  # 🚀 Back to 70B for deep visual & design auditing
        api_key=os.getenv("GROQ_API_KEY")
    )
    
    prompt = ChatPromptTemplate.from_template("""
    You are a premium Product Design Director and QA Auditor AI. Your job is to thoroughly inspect code files generated for a feature.
    
    Original Request: {task}
    Generated Code Assets:
    {generated_code}
    
    STRICT VISUAL & LOGICAL AUDIT CRITERIA:
    1. **SaaS Aesthetics:** The design must look like a high-end, premium dashboard app. If it is just a flat dark box with basic gray text, REJECT it.
    2. **Layout Depth:** It must feature structured cards (`bg-slate-900/60` or similar), clear border separations (`border-slate-800`), smooth layout padding, and a cohesive obsidian/dark theme palette.
    3. **Typography & Controls:** Core text assets (like timers or headings) must use modern gradient highlights and bold weights. Interactive controls and buttons must feature elegant hover scales, rounded transitions, and prominent glow effects.
    4. **Functional Completeness:** The core logic, states, tracking tables, and modals requested by the user must be fully coded and functional. No empty comment placeholders or incomplete components.
    
    If the layout looks amateur, lacks visual depth, or omits modern utility styles, reply with "REJECT" followed by explicit architectural feedback detailing exactly how the coder can elevate the interface layout.
    If the codebase is completely robust, premium, and operational, reply with exactly one word: PASS.
    """)
    
    # Safely convert code dictionary to string for the prompt
    code_str = json.dumps(state["generated_code"], indent=2)
    
    chain = prompt | llm
    response = chain.invoke({"task": state["task"], "generated_code": code_str})
    feedback = response.content.strip()
    
    print(f"Reviewer Assessment: {feedback[:60]}...")
    
    return {
        "review_feedback": feedback,
        "iterations": state.get("iterations", 0) + 1,
        "logs": state.get("logs", []) + [f"Reviewer evaluation complete (Attempt {state.get('iterations', 0) + 1})."]
    }