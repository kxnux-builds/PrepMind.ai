from openai import OpenAI
from dotenv import load_dotenv
from tools import TOOLS, FUNC_NAME_TO_FUNC_MAP
import os
import json

load_dotenv()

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
    inp = input("Q. -> ").strip()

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
            response = client.chat.completions.create(
                model=os.getenv("MODEL"),
                messages=messages,
                tools=TOOLS,
                tool_choice="auto",
                temperature=0
            )
            
            if not response.choices:
                raise RuntimeError("Something went wrong. No response from AI.")

            ans = response.choices[0].message

            # No more tool calls: display the final answer.
            if not ans.tool_calls:
                messages.append({
                    "role": "assistant",
                    "content": ans.content or ""
                })
                print("Ans. ->", ans.content or "")
                break

            # Save the assistant message containing tool calls.
            messages.append(ans.model_dump(exclude_none=True))

            # Execute each requested tool.
            for call in ans.tool_calls:
                name = call.function.name
                try:
                    args = json.loads(call.function.arguments or "{}")

                    func = FUNC_NAME_TO_FUNC_MAP.get(name)

                    if func:
                        result = func(**args)
                    else:
                        result = "Unknown function"
                        
                except Exception as e:
                    result = f"Tool execution failed: {type(e).__name__}: {e}"

                messages.append({
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": str(result)
                })
        # when max limit reached
        else:
            print("Ans. -> ","Sorry, Maximum tool-call iterations reached.")
            messages.append({
                "role": "assistant",
                "content": "Maximum tool-call iterations reached."
            })
            
    except Exception as e:
        print("Exception type ->", type(e).__name__)
        print("Error message ->", e)

        # Remove messages added during this failed turn.
        del messages[history_length:]
