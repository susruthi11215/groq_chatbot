from groq import Groq
from dotenv import load_dotenv
import os
import json         

# load API_KEY from .env file
load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# File where chat history will be stored
history_file = "chat_history.json"

# system prompt
system_prompt = "You are a helpful assistant that answers questions and engages in friendly conversation."

# Load previous chat history if it exists
def load_chat_history():
    if os.path.exists(history_file):
        with open(history_file, "r") as f:
            print("📂 Loaded previous chat history.")
            return json.load(f)
    else:
        print("📂 No previous chat history found. Starting fresh.")
        return [{"role": "system", "content": system_prompt}]

# Save chat history to file
def save_chat_history(messages):
    with open(history_file, "w") as f:
        json.dump(messages, f, indent=2)
    print("💾 Chat history saved.")

# Clear chat history
def clear_chat_history():
    if os.path.exists(history_file):
        os.remove(history_file)
        print("🗑️ Chat history cleared.")
    else:
        print("⚠️ No history file found to clear.")  

# Load history when bot starts
messages = load_chat_history()
print("🤖 Chatbot ready!")
print("Commands: 'quit' = exit & save | 'save' = save chat | 'clear' = clear history\n")

while True:
    user_input = input("You: ").strip()

    if user_input.lower() == "quit":
        save_chat_history(messages)  
        print("Bye!")
        break

    elif user_input.lower() == "save":
        save_chat_history(messages)
        continue

    elif user_input.lower() == "clear":
        clear_chat_history()
        messages = [{"role": "system", "content": system_prompt}]
        continue

    elif user_input == "":
        continue

    # Add user message to history
    messages.append({"role": "user", "content": user_input})

    # Send to Groq API
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=messages
    )

    # Get the reply
    reply = response.choices[0].message.content

    # Add bot reply to history
    messages.append({"role": "assistant", "content": reply})

    print(f"Bot: {reply}\n")