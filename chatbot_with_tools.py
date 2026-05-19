from groq import Groq
from dotenv import load_dotenv
import os
import json
import requests
from datetime import datetime

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# -----------------------------------------------
# STEP 1 — Define your tool functions
# -----------------------------------------------

def get_current_time():
    now = datetime.now()
    return f"Current date and time is: {now.strftime('%Y-%m-%d %H:%M:%S')}"

def calculate(expression):
    try:
        result = eval(expression)
        return f"Result of {expression} = {result}"
    except:
        return "Invalid math expression"

def web_search(query):
    try:
        url = f"https://api.duckduckgo.com/?q={query}&format=json&no_html=1"
        response = requests.get(url)
        data = response.json()
        
        # Get abstract text
        if data.get("AbstractText"):
            return data["AbstractText"]
        
        # Get related topics if no abstract
        elif data.get("RelatedTopics"):
            results = []
            for topic in data["RelatedTopics"][:3]:
                if "Text" in topic:
                    results.append(topic["Text"])
            return "\n".join(results) if results else "No results found"
        
        else:
            return "No search results found"
    except:
        return "Search failed"

# -----------------------------------------------
# STEP 2 — Define tools for Groq API
# -----------------------------------------------

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Get the current date and time. Use this when user asks about current time or date.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Calculate a math expression. Use this for any math calculations.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "The math expression to calculate. Example: 2+2, 10*5, 100/4"
                    }
                },
                "required": ["expression"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": "Search the web for current information. Use this when user asks about recent events, news, or anything that needs current information.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The search query to look up"
                    }
                },
                "required": ["query"]
            }
        }
    }
]

# -----------------------------------------------
# STEP 3 — Function to run the right tool
# -----------------------------------------------

def run_tool(tool_name, tool_args):
    print(f"\n🔧 Using tool: {tool_name}")
    
    if tool_name == "get_current_time":
        return get_current_time()
    
    elif tool_name == "calculate":
        return calculate(tool_args["expression"])
    
    elif tool_name == "web_search":
        return web_search(tool_args["query"])
    
    else:
        return "Tool not found"

# -----------------------------------------------
# STEP 4 — Chat function with tool support
# -----------------------------------------------

def chat_with_tools(user_input, messages):
    
    # Add user message
    messages.append({"role": "user", "content": user_input})
    
    # Send to Groq with tools
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages,
        tools=tools,
        tool_choice="auto"  # AI decides when to use tools
    )
    
    message = response.choices[0].message
    
    # -----------------------------------------------
    # Did AI want to use a tool?
    # -----------------------------------------------
    if message.tool_calls:
        
        # Add AI's tool request to messages
        messages.append(message)
        
        # Run each tool AI requested
        for tool_call in message.tool_calls:
            tool_name = tool_call.function.name
            tool_args = json.loads(tool_call.function.arguments)
            
            # Run the tool
            tool_result = run_tool(tool_name, tool_args)
            
            # Add tool result to messages
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": tool_result
            })
        
        # Send tool results back to Groq
        # Groq forms final answer using tool results
        final_response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            tools=tools
        )
        
        reply = final_response.choices[0].message.content
    
    else:
        # AI didn't need any tool — direct answer
        reply = message.content
    
    # Add final reply to messages
    messages.append({"role": "assistant", "content": reply})
    
    return reply, messages

# -----------------------------------------------
# STEP 5 — Main chat loop
# -----------------------------------------------

system_prompt = """You are a helpful assistant with access to tools.
Use get_current_time for time/date questions.
Use calculate for any math problems.
Use web_search for current events or information you don't know.
"""

messages = [{"role": "system", "content": system_prompt}]

print("🤖 Chatbot with Tools ready! Type 'quit' to exit.\n")
print("Try asking:")
print("  - What time is it?")
print("  - What is 1234 * 5678?")
print("  - Search for latest AI news\n")

while True:
    user_input = input("You: ").strip()
    
    if user_input.lower() == "quit":
        print("Bye!")
        break
    
    if user_input == "":
        continue
    
    reply, messages = chat_with_tools(user_input, messages)
    print(f"\nBot: {reply}\n")