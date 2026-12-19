
import json

from app.llm import generate_response


def evaluate_research(question, research_plan, evidence):

    messages = [
        {
            "role": "system",
            "content": (
                "You are a research evaluator. "
                "Evaluate whether the collected evidence "
                "is sufficient to answer the research question. "
                "Check coverage of every research subtopic. "
                "Identify missing information and suggest "
                "specific searches to fill the gaps. "

                "Return ONLY valid JSON using this structure:\n"
                "{\n"
                '  "verdict": "SUFFICIENT or INSUFFICIENT",\n'
                '  "missing_information": ["item 1", "item 2"],\n'
                '  "next_searches": ["search 1", "search 2"]\n'
                "}"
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

    response = generate_response(
        messages=messages,
        max_tokens=700
    )

    try:
        evaluation = json.loads(response)

        # Validate required fields
        required_fields = [
            "verdict",
            "missing_information",
            "next_searches"
        ]

        for field in required_fields:
            if field not in evaluation:
                raise ValueError(f"Missing field: {field}")

        # Validate verdict
        verdict = evaluation["verdict"].upper()

        if verdict not in ["SUFFICIENT", "INSUFFICIENT"]:
            raise ValueError("Invalid research verdict")

        # Validate list fields
        if not isinstance(evaluation["missing_information"], list):
            raise ValueError("missing_information must be a list")

        if not isinstance(evaluation["next_searches"], list):
            raise ValueError("next_searches must be a list")

        evaluation["verdict"] = verdict

        return evaluation

    except (json.JSONDecodeError, ValueError, AttributeError) as error:

        print(f"Research evaluation parsing failed: {error}")

        return {
            "verdict": "INSUFFICIENT",
            "missing_information": [
                "Evaluation could not be parsed correctly."
            ],
            "next_searches": [
                question
            ]
        }
