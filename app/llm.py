
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found in environment variables")

client = Groq(api_key=api_key)


def generate_response(
    messages,
    max_tokens=1000,
    tools=None,
    tool_choice="auto",
    return_raw=False
):
    request_params = {
        "model": "openai/gpt-oss-20b",
        "messages": messages,
        "max_completion_tokens": max_tokens
    }

    # Send tool configuration only while tools are available.
    if tools:
        request_params["tools"] = tools
        request_params["tool_choice"] = tool_choice

    response = client.chat.completions.create(**request_params)

    usage = response.usage
    if usage is not None:
        print(
            "LLM token usage: "
            f"prompt={usage.prompt_tokens}, "
            f"completion={usage.completion_tokens}, "
            f"total={usage.total_tokens}"
        )
    else:
        print("LLM token usage unavailable in response.")

    if return_raw:
        return response

    return response.choices[0].message.content
