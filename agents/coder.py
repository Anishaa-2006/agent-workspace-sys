# agents/coder.py
import os
import json
import time  # 🆕 Import time to handle rate limit pauses
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate

def coder_node(state: dict) -> dict:
    print("\n--- RUNNING CODER AGENT (LLM) ---")
    time.sleep(5)  # 🆕 Give the Groq API a 5-second breather before invocation
    
    llm = ChatGroq(
        model="llama-3.3-70b-versatile",  # 🚀 Upgraded to 70B for bulletproof logic and design
        api_key=os.getenv("GROQ_API_KEY")
    )
    
    # Check if this is a rebuild or a first pass
    feedback = state.get("review_feedback", "None. This is your first attempt.")
    
    prompt = ChatPromptTemplate.from_template("""
    You are an elite Frontend Architect AI specializing in premium SaaS visual aesthetics. Your task is to output final web code based on the provided architecture specs.
    
    System Architecture Design:
    {architecture}
    
    Previous Review Feedback (Fix anything noted here):
    {feedback}
    
    CRITICAL VISUAL DESIGN SPECIFICATIONS (DO NOT SKIP THESE):
    1. **Color Palette:** Use a premium dark mode layout. Background must be an ultra-dark slate/obsidian hue (`bg-[#0B0F19]`). Main layout cards must use an elevated, lighter shade (`bg-[#1E293B]` or `bg-slate-900/60`) with crisp borders (`border border-slate-800`) to create strong container separation.
    2. **Typography:** Use modern, crisp sans-serif configurations. The main timer text must be massive, tracking-tight, bold, and utilize a vibrant, clean gradient highlight (e.g., `text-transparent bg-clip-text bg-gradient-to-r from-cyan-400 to-blue-500 font-extrabold tracking-tighter text-7xl`).
    3. **Interactive Components:** Buttons must look like a high-end web app, not default blocks:
       - Active/Start action: High-visibility electric teal or neon blue (`bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 shadow-lg shadow-cyan-500/20 text-white font-medium rounded-xl px-6 py-3 transition-all duration-200 transform hover:-translate-y-0.5`).
       - Destructive/Stop action: Muted charcoal that scales or highlights on hover to look fluid.
    4. **Layout Architecture:** Center everything beautifully with responsive max-widths and generous padding (`p-8` or `p-12`). Containers need clean, soft corners (`rounded-2xl` or `rounded-3xl`) and noticeable shadow depth (`shadow-2xl`).
    5. **Tables & Modals:** Tables must feature smooth, transparent tracking rows, soft headers, proper spacing, and crisp details.
    
    Output your answer strictly as a valid JSON dictionary where keys are filenames and values are the complete file strings.
    Do not add markdown formatting, backticks, or conversations outside the raw JSON code block.
    """)
    
    chain = prompt | llm
    response = chain.invoke({
        "architecture": state["architecture"],
        "feedback": feedback
    })
    
    # Clean up any potential markdown text around the raw JSON block
    content = response.content.strip()
    
    # 🚀 Robust fallback: Extract just the content between the first '{' and last '}' characters
    if "{" in content and "}" in content:
        content = content[content.find("{"):content.rfind("}")+1]
        
    try:
        code_files = json.loads(content)
    except Exception as e:
        # Fallback rescue if it still misses parsing rules
        code_files = {
            "failed_code_output.html": f"Parsing Error: {str(e)}\n\nRaw Output:\n{response.content}"
        }
        
    return {
        "generated_code": code_files,
        "logs": state.get("logs", []) + ["Coder compiled polished UI code frames."]
    }