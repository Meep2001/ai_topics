
import os
import json

from groq import Groq
from dotenv import load_dotenv

from tool_schemas import tools
from tools import (
    get_current_date,
    calculate,
    search_learning_notes
)

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL = os.getenv("GROQ_MODEL")

available_tools = {
    "get_current_date": get_current_date,
    "calculate": calculate,
    "search_learning_notes": search_learning_notes
}


def execute_tool(tool_call):
    function_name = tool_call.function.name
    arguments = json.loads(tool_call.function.arguments)

    function = available_tools.get(function_name)

    if function is None:
        return "Unknown tool"

    try:
        result = function(**arguments)
        return str(result)
    except Exception as error:
        return f"Tool error: {error}"

messages = [
    {
        "role": "system",
        "content": (
            "You are a helpful AI engineering learning assistant. "
            "Use available tools when needed. "
            "Remember the conversation context."
        )
    }
]

def run_agent(user_input):
    # messages.append({ "role": "user",  "content": user_input })
    while True:

        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=tools,
            tool_choice="auto",
            temperature=0.2
        )

        message = response.choices[0].message

        # Add the assistant response to conversation history
        messages.append(message.model_dump(exclude_none=True))

        # Stop if the LLM does not request any tools
        if not message.tool_calls:
            return message.content

        # Execute every requested tool
        for tool_call in message.tool_calls:

            result = execute_tool(tool_call)

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result
            })


if __name__ == "__main__":

    while True:
        question = input("\nYou: ")

        if question.lower() in ["exit", "quit"]:
            break

        answer = run_agent(question)

        print("\nAssistant:", answer)
