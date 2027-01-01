
import os
from dataclasses import dataclass
import logging

from dotenv import load_dotenv
from groq import Groq

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found in environment variables")

client = Groq(api_key=api_key)
logger = logging.getLogger(__name__)


@dataclass
class LLMErrorResponse:

    error: str
    message: str
    status_code: int | None = None


def _get_error_details(error):

    status_code = getattr(error, "status_code", None)

    if status_code is None:
        response = getattr(error, "response", None)
        status_code = getattr(response, "status_code", None)

    message = str(error).strip()

    body = getattr(error, "body", None)
    if isinstance(body, dict):
        body_error = body.get("error")
        if isinstance(body_error, dict) and body_error.get("message"):
            message = body_error["message"]

    if not message:
        message = error.__class__.__name__

    return status_code, message


def generate_response(
    messages,
    max_tokens=1000,
    tools=None,
    tool_choice="auto",
    return_raw=False
):
    try:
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

        if return_raw:
            return response

        return response.choices[0].message.content

    except Exception as error:
        status_code, message = _get_error_details(error)
        logger.warning(
            "LLM request failed with status %s: %s",
            status_code,
            message
        )

        if return_raw:
            return LLMErrorResponse(
                error="LLM_REQUEST_FAILED",
                message=message,
                status_code=status_code
            )

        return f"LLM request failed: {message}"
