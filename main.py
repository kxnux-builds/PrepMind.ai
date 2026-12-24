import os
from types import SimpleNamespace
from openai import OpenAI
from dotenv import load_dotenv
from tools import TOOLS, run_tool
from utilities.utility import log

load_dotenv()

def tool_calls_payload(tool_calls):
    payload =[]
    
    for tool_call in tool_calls:
        item ={
            "id":tool_call.id,
            "type":"function",
            "function":{
                "name":tool_call.function.name,
                "arguments": tool_call.function.arguments
            }
        }
        payload.append(item)
        
    return payload

def stream_chat(client, messages):
    
    stream = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=messages,
        tools=TOOLS,
        tool_choice="auto",
        stream=True
    )
    
    full_response = ""
    calls = {}
    flag = False
    
    try:
        for chunk in stream:
            if not chunk.choices:
                continue
            
            delta = chunk.choices[0].delta
            
            if delta.content:
                if not flag:
                    print("\nAns. ->", end="", flush=True)
                    flag = True
                    
                print(delta.content, end = "", flush=True)
                full_response += delta.content

            for tc in (delta.tool_calls or []):
                tool_call = calls.setdefault(
                    tc.index,
                    SimpleNamespace(id=None, function=SimpleNamespace(name="", arguments="")),
                )
                if tc.id:
                    tool_call.id = tc.id
                if tc.function and tc.function.name:
                    tool_call.function.name += tc.function.name
                if tc.function and tc.function.arguments:
                    tool_call.function.arguments += tc.function.arguments

        if flag:
            print() # for next line after print ans
        
        call_list =[]
        for key in sorted(calls):
            call_list.append(calls[key])
        
        return full_response, call_list
    
    except Exception as e:
        print("\nException type ->", type(e).__name__)
        print("Error message ->", e)
        raise
            
    

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

messages = [
    {
        "role": "system",
        "content": (
            "You are a helpful AI assistant. "
            "Answer clearly and accurately. "
            "Use available tools when necessary. "
            "For current date and time, use curDateTime. "
            "For weather questions, use curWeather. "
            "If no city is specified, use the default city. "
            "After receiving tool results, provide a natural answer."
        )
    }
]

while True:
    inp = input("\nQ. -> ").strip()

    if not inp:
        print("Please enter a question.")
        continue

    if inp.lower() in ["stop", "exit", "bye", "close", "quit"]:
        print("Thank you for chatting!")
        break

    history_length = len(messages)
    messages.append({"role": "user", "content": inp})
    
    max_limit = 10
    limit = 0

    try:
        while limit < max_limit:
            limit += 1
            
            log(f"  Sending request to Model & Attempt: {limit}")
            
            content, tool_calls = stream_chat(client, messages)

            if not tool_calls:
                messages.append({
                "role": "assistant",
                "content": content
                })
                break

            messages.append({
                "role": "assistant",
                "content": content or None,
                "tool_calls": tool_calls_payload(tool_calls)
            })
            log(f"  Tool calls requested: {len(tool_calls)}")

            # Execute each requested tool.
            for call in tool_calls:
                if not call.id or not call.function.name:
                    raise ValueError("Incomplete tool call received.")
                
                result = run_tool(call)

                messages.append({
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": str(result)
                })
        # when max limit reached
        else:
            print("\nAns. -> ","Sorry, Maximum tool-call iterations reached.")
            messages.append({
                "role": "assistant",
                "content": "Maximum tool-call iterations reached."
            })
            
    except Exception as e:
        print("\nException type ->", type(e).__name__)
        print("Error message ->", e)

        # Remove messages added during this failed turn.
        del messages[history_length:]
