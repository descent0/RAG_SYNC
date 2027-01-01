
import json

from app.tools.registry import available_tools


def execute_tools(assistant_message, messages, state):

    messages.append(assistant_message)

    for tool_call in assistant_message.tool_calls:

        function_name = tool_call.function.name
        arguments = json.loads(tool_call.function.arguments)

        print(f"\nExecuting tool: {function_name}")
        print("Arguments:", arguments)

        tool_config = available_tools.get(function_name)

        if not tool_config:
            result = {
                "success": False,
                "error": f"Unknown tool: {function_name}"
            }

        else:
            duplicate_key = tool_config.get("duplicate_key")

            if duplicate_key:
                value = arguments[duplicate_key]

                if state.is_duplicate(duplicate_key, value):
                    result = {
                        "success": False,
                        "error": "This operation has already been performed."
                    }

                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps(result)
                    })

                    continue

            try:
                function_to_call = tool_config["function"]
                tool_result = function_to_call(**arguments)

                # Check whether the tool returned an error.
                if isinstance(tool_result, dict) and tool_result.get("error"):
                    result = {
                        "success": False,
                        "error": tool_result["error"]
                    }

                else:
                    # Mark as processed only after successful execution.
                    if duplicate_key:
                        state.mark_processed(duplicate_key, value)

                    evidence_type = tool_config.get("evidence_type", "unknown")
                    unique_evidence = state.add_evidence(
                        evidence_type,
                        tool_result
                    )

                    result = {
                        "success": True,
                        "data": unique_evidence
                    }

            except Exception as error:
                result = {
                    "success": False,
                    "error": str(error)
                }

        messages.append({
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": json.dumps(result, ensure_ascii=False)
        })
