from groq import Groq
from dotenv import load_dotenv
import os

# Paste your API key here
load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# This stores the conversation history
messages = []

print("🤖 Chatbot ready! Type 'quit' to exit.\n")

while True:
    user_input = input("You: ")

    if user_input.lower() == "quit":
        print("Bye!")
        break

    # Add user message to history
    messages.append({"role": "user", "content": user_input})

    # Send to Groq API
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",   # free & fast model
        messages=messages
    )

    # Get the reply
    reply = response.choices[0].message.content

    # Add bot reply to history (so it remembers context)
    messages.append({"role": "assistant", "content": reply})

    print(f"Bot: {reply}\n")