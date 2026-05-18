from flask import Flask, render_template, request, jsonify, session
from groq import Groq
from dotenv import load_dotenv
import os
import json

# Setup
load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

app = Flask(__name__)
app.secret_key = "your_secret_key_123"  # needed for session

# Files and prompts
history_file = "chat_history.json"

system_prompt = "You are a helpful assistant that answers questions and engages in friendly conversation."

# Load chat history
def load_chat_history():
    if os.path.exists(history_file):
        with open(history_file, "r") as f:
            return json.load(f)
    else:
        return [{"role": "system", "content": system_prompt}]

# Save chat history
def save_chat_history(messages):
    with open(history_file, "w") as f:
        json.dump(messages, f, indent=2)

# -----------------------------------------------
# ROUTE 1 — Home page
# -----------------------------------------------
@app.route("/")
def index():
    return render_template("index.html")

# -----------------------------------------------
# ROUTE 2 — Chat endpoint
# -----------------------------------------------
@app.route("/chat", methods=["POST"])
def chat():
    user_input = request.json.get("message")

    # Load history
    messages = load_chat_history()

    # Add user message
    messages.append({"role": "user", "content": user_input})

    # Send to Groq
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages
    )

    # Get reply
    reply = response.choices[0].message.content

    # Add reply to history
    messages.append({"role": "assistant", "content": reply})

    # Save updated history
    save_chat_history(messages)

    # Send reply back to browser
    return jsonify({"reply": reply})

# -----------------------------------------------
# ROUTE 3 — Clear history
# -----------------------------------------------
@app.route("/clear", methods=["POST"])
def clear():
    if os.path.exists(history_file):
        os.remove(history_file)
    return jsonify({"status": "cleared"})

# Run the app
if __name__ == "__main__":
    app.run(debug=True)