# graph.py
from langgraph.graph import StateGraph, END
from states import AgentState
from agents.planner import planner_node
from agents.architect import architect_node
from agents.coder import coder_node
from agents.reviewer import reviewer_node
from langgraph.checkpoint.memory import MemorySaver
from langchain_groq import ChatGroq

def conversation_router(state: AgentState):
    """Inspects the user's input to see if they gave the green light to build code."""
    last_user_message = state["task"].lower().strip()
    
    # Trigger keywords to kick off the heavy development pipeline
    trigger_keywords = ["okk", "ok", "build", "run", "generate", "start", "execute"]
    
    if any(keyword == last_user_message or f" {keyword} " in f" {last_user_message} " for keyword in trigger_keywords):
        print("🚀 Code generation sequence authorized! Routing to Planner.")
        return "go_build"
    
    print("💬 Standard conversational message detected. Routing to Chatbot.")
    return "just_chat"

def chatbot_node(state: AgentState):
    """A fast, lightweight node that answers questions without generating local files."""
    # 🚀 FIX: Switched to the active, supported llama-3.1-8b-instant model
    llm = ChatGroq(model_name="llama-3.1-8b-instant", temperature=0.5) 
    
    # Build history context for the LLM
    messages = []
    for msg in state.get("history", []):
        messages.append((msg["role"], msg["content"]))
        
    # Inject system instructions to guide the conversation flow
    messages.insert(0, (
        "system", 
        "You are an expert software consultant. Help the user brainstorm, clarify requirements, "
        "or answer questions. When they are happy with the plan, tell them to type 'okk' to build it."
    ))
    
    response = llm.invoke(messages)
    
    # Update state logs with the chatbot reply and custom flag string
    return {
        "review_feedback": response.content,
        "logs": state.get("logs", []) + ["Chatbot conversation node executed."]
    }

def route_code_assessment(state: dict):
    """The brain path switcher: checks if reviewer passed the assets or hit iteration caps."""
    feedback = state.get("review_feedback", "").upper()
    total_loops = state.get("iterations", 0)
    
    # 💸 BUDGET SAVER: Force immediate deployment on pass 1 to save free API credits
    if total_loops >= 1:
        print("🛑 Loop cap reached. Forcing immediate deployment to save API credits.")
        return "deploy"
        
    if "REJECT" in feedback:
        print("❌ Code rejected by reviewer. Routing back to Coder.")
        return "fix_code"
        
    print("✅ Code passed inspection! Routing to final file saver.")
    return "deploy"

def build_workflow():
    workflow = StateGraph(AgentState)

    # Add all 5 agent nodes (including the new chatbot)
    workflow.add_node("chatbot", chatbot_node)
    workflow.add_node("planner", planner_node)
    workflow.add_node("architect", architect_node)
    workflow.add_node("coder", coder_node)
    workflow.add_node("reviewer", reviewer_node)

    # 🚀 Gateway Router: The entry point now splits based on user intent
    workflow.set_conditional_entry_point(
        conversation_router,
        {
            "just_chat": "chatbot",
            "go_build": "planner"
        }
    )

    # Chatbot node finishes execution immediately to await next user input
    workflow.add_edge("chatbot", END)

    # Link the standard multi-agent coding nodes
    workflow.add_edge("planner", "architect")
    workflow.add_edge("architect", "coder")
    workflow.add_edge("coder", "reviewer")
    
    # Add the decision junction loop
    workflow.add_conditional_edges(
        "reviewer",
        route_code_assessment,
        {
            "fix_code": "coder",   # Loops back to Coder node
            "deploy": END          # Exits the engine
        }
    )

    # Compile the graph workflow equipped with internal state memory
    memory = MemorySaver()
    return workflow.compile(checkpointer=memory)