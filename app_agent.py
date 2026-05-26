# app_agent.py
from dotenv import load_dotenv
import os

# Explicitly load the .env file from the current directory
load_dotenv()

from graph import build_workflow

def save_generated_files(generated_code: dict, target_folder: str = "generated_project"):
    """Creates a local directory and writes all AI generated files to disk."""
    # Create the root folder path (D:\RAG-SYS\generated_project)
    base_path = os.path.join(os.getcwd(), target_folder)
    
    if not os.path.exists(base_path):
        os.makedirs(base_path)
        print(f"\n📁 Created new deployment folder at: {base_path}")
        
    for filename, file_content in generated_code.items():
        # Clean up the filename path to ensure windows handles sub-folders safely
        clean_filename = filename.replace("/", os.sep)
        file_path = os.path.join(base_path, clean_filename)
        
        # Create sub-folders if the AI structured files inside directories
        file_dir = os.path.dirname(file_path)
        if not os.path.exists(file_dir):
            os.makedirs(file_dir)
            
        # Write the actual string content into the physical file
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(file_content)
            print(f"📄 Successfully wrote: {clean_filename}")

def main():
    print("--- AGENTIC CODER BUDDY INITIALIZED ---")
    
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        print("❌ ERROR: GROQ_API_KEY not found in environment variables!")
        return
        
    app = build_workflow()
    
    # You can change this prompt to anything you want!
    user_prompt = "Create a modern simple calculator web application with a dark mode toggle"
    
    initial_state = {
        "task": user_prompt,
        "plan": "",
        "architecture": "",
        "generated_code": {},
        "logs": []
    }
    
    print(f"Starting agent workflow for prompt: '{user_prompt}'...")
    final_output = app.invoke(initial_state)
    
    print("\n================ SYSTEM EXECUTION COMPLETE ================")
    print(f"Final Logs: {final_output['logs']}")
    
    # Trigger our new file saver function
    if final_output.get("generated_code"):
        save_generated_files(final_output["generated_code"])
        print("\n🎉 All project files are live and ready to view!")
    else:
        print("⚠ No code was generated to save.")

if __name__ == "__main__":
    main()