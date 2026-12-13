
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
            "You are a senior experienced programmer. "
            "Answer clearly, simply, and accurately."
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

    try:
        while True:
            response = client.chat.completions.create(
                model=os.getenv("MODEL"),
                messages=messages,
                tools=TOOLS
            )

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
                try:
                    name = call.function.name
                    args = json.loads(call.function.arguments or "{}")

                    func = FUNC_NAME_TO_FUNC_MAP.get(name)

                    if func is None:
                        raise ValueError(f"Unknown tool: {name}")

                    result = func(**args)

                except Exception as tool_error:
                    result = {"error": str(tool_error)}

                messages.append({
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": (
                        result if isinstance(result, str)
                        else json.dumps(result, default=str)
                    )
                })

    except Exception as e:
        print("Exception type ->", type(e).__name__)
        print("Error message ->", e)

        # Remove messages added during this failed turn.
        del messages[history_length:]
