# states.py
from typing import TypedDict, List, Dict

class AgentState(TypedDict):
    task: str
    plan: str
    architecture: str
    generated_code: Dict[str, str]
    review_feedback: str          # 🆕 Stores debugger error notes
    iterations: int               # 🆕 Tracks how many loops have occurred
    logs: List[str]
    history: List[Dict[str, str]] # 🆕 Holds message context across multi-turn chats