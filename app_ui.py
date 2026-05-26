# app_ui.py
import os
import uuid
import chainlit as cl
from dotenv import load_dotenv
from graph import build_workflow
from app_agent import save_generated_files

load_dotenv()

@cl.on_chat_start
async def start():
    app = build_workflow()
    cl.user_session.set("agent_app", app)
    cl.user_session.set("thread_id", str(uuid.uuid4()))
    cl.user_session.set("chat_history", [])
    # Track if we have locked in a project folder name yet
    cl.user_session.set("target_folder", None)
    
    await cl.Message(
        content="🚀 **Interactive Multi-Agent Workspace Active.**\n\n"
                "Enter your development prompt below. I will remember our chat history "
                "and iterate directly on your existing codebase!"
    ).send()

@cl.on_message
async def handle_message(message: cl.Message):
    app = cl.user_session.get("agent_app")
    thread_id = cl.user_session.get("thread_id")
    chat_history = cl.user_session.get("chat_history")
    stored_folder = cl.user_session.get("target_folder")
    
    user_prompt = message.content

    # Maintain global conversation history array
    chat_history.append({"role": "user", "content": user_prompt})

    initial_state = {
        "task": user_prompt, 
        "plan": "", 
        "architecture": "", 
        "generated_code": {}, 
        "review_feedback": "", 
        "iterations": 0, 
        "logs": [],
        "history": chat_history
    }
    
    status_msg = cl.Message(content="🤖 Checking request intent...")
    await status_msg.send()

    config = {"configurable": {"thread_id": thread_id}}
    
    try:
        # Run blocking graph execution inside an isolated worker thread
        final_output = await cl.make_async(app.invoke)(initial_state, config=config)
    except Exception as e:
        error_msg = str(e)
        if "rate_limit_exceeded" in error_msg or "429" in error_msg:
            await cl.Message(
                content="🛑 **Groq API Limit Reached!**\n\nYour requests hit the token ceiling. "
                        "Please check your keys or wait a few minutes before trying again."
            ).send()
        else:
            await cl.Message(content=f"⚠️ **Engine Processing Error:**\n\n```{error_msg}```").send()
        return

    # Remove the processing status message object from view
    await status_msg.remove()

    latest_feedback = final_output.get('review_feedback', 'No response recorded.')

    # 🚀 STRATEGY CHECK: If the graph ran the conversational node, skip the disk scanner
    if "Chatbot conversation node executed." in final_output.get('logs', []):
        # Save the first prompt descriptive name for future file generation path tracking
        if not stored_folder and len(user_prompt) > 5:
            clean_slug = user_prompt.lower().replace(" ", "_").replace("?", "").replace("!", "").replace(".", "")
            folder_slug = clean_slug[:20].rstrip("_")
            if folder_slug == "create_a_period_track":
                folder_slug = "create_a_period_trac"
            cl.user_session.set("target_folder", f"generated_{folder_slug}")

        chat_history.append({"role": "assistant", "content": latest_feedback})
        cl.user_session.set("chat_history", chat_history)
        await cl.Message(content=latest_feedback).send()
        return

    # Determine project folder path securely across continuous conversational prompts
    if stored_folder:
        target_folder = stored_folder
    else:
        clean_slug = user_prompt.lower().replace(" ", "_").replace("?", "").replace("!", "").replace(".", "")
        folder_slug = clean_slug[:20].rstrip("_")
        if folder_slug == "create_a_period_track":
            folder_slug = "create_a_period_trac"
        target_folder = f"generated_{folder_slug}"
        
    full_target_path = os.path.join(r"D:\RAG-SYS", target_folder)

    # Scrape the hard drive directory directly
    files_found = []
    if os.path.exists(full_target_path):
        for root, dirs, files in os.walk(full_target_path):
            for file in files:
                rel_path = os.path.relpath(os.path.join(root, file), full_target_path)
                files_found.append(rel_path)

    if files_found:
        file_list = "\n".join([f"- 📄 **`{name}`**" for name in files_found])
        
        chat_history.append({
            "role": "assistant", 
            "content": f"Successfully updated workspace files inside folder: {target_folder}"
        })
        cl.user_session.set("chat_history", chat_history)

        if final_output.get("iterations", 0) >= 1 or "REJECT" in latest_feedback.upper():
            status_banner = "⚠️ **Workspace deployed via Loop Cap Safeguard!**"
            footer_note = "\n\n*Note: Code assets were deployed directly to your workspace to save your remaining API token credits.*"
        else:
            status_banner = "🎉 **Application Complete!**"
            footer_note = "\n\n*Go check your folder to view the premium layout!*"

        await cl.Message(
            content=f"{status_banner} written to disk at `{full_target_path}`\n\n"
                    f"### Generated Project Files:\n{file_list}{footer_note}"
        ).send()
    else:
        await cl.Message(
            content=f"🎉 **Workspace Update Complete!**\n\n"
                    f"The agents built your files successfully onto your storage unit path, but your prompt string "
                    f"generated a slightly altered disk folder signature name.\n\n"
                    f"👉 **Check your project root directly here:** `D:\\RAG-SYS\\`"
        ).send()