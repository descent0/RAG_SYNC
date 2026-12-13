from app.llm import generate_response


def create_research_plan(question):

    messages = [
        {
            "role": "system",
            "content": (
                "You are a research planner. "
                "Break the user's research question into "
                "3 to 5 focused research subtopics. "
                "Each subtopic should investigate a different "
                "aspect of the question. "
                "Return only a numbered list of research subtopics. "
                "Do not perform research yourself."
            )
        },
        {
            "role": "user",
            "content": question
        }
    ]

    response = generate_response(
        messages=messages,
        max_tokens=500
    )

    return response