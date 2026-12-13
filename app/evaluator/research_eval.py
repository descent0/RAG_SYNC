from app.llm import generate_response


def evaluate_research(question, research_plan, evidence):

    messages = [
        {
            "role": "system",
            "content": (
                "Return your evaluation in this exact format:\n"
                "VERDICT: SUFFICIENT or INSUFFICIENT\n"
                "MISSING: List the missing information.\n"
                "NEXT_SEARCHES: Suggest 2-3 specific searches "
                "that would fill the gaps.\n"
            )
        },
        {
            "role": "user",
            "content": (
                f"Research question:\n{question}\n\n"
                f"Research plan:\n{research_plan}\n\n"
                f"Collected evidence:\n{evidence}"
            )
        }
    ]

    return generate_response(
        messages=messages,
        max_tokens=700
    )