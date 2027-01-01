
import json
import logging

from app.llm import generate_response


logger = logging.getLogger(__name__)


def _fallback_evaluation(question, message):

    logger.warning("Research evaluation failed: %s", message)

    return {
        "verdict": "INSUFFICIENT",
        "missing_information": [
            "Evaluation could not be completed correctly."
        ],
        "next_searches": [
            question
        ]
    }


def evaluate_research(question, research_plan, evidence):

    evidence_summary = []

    for item in evidence:

        if not isinstance(item, dict):
            continue

        data = item.get("data", {})
        credibility = item.get("credibility")
        content = data.get("content", "") if isinstance(data, dict) else str(data)

        evidence_summary.append({
            "source_type": item.get("source_type"),
            "title": data.get("title") if isinstance(data, dict) else None,
            "url": data.get("url") if isinstance(data, dict) else None,
            "content": str(content)[:1000],
            "credibility": credibility
        })

    messages = [
        {
            "role": "system",
            "content": (
                "You are a research evaluator. "
                "Evaluate whether the collected evidence "
                "is sufficient to answer the research question. "

                "Check coverage of every research subtopic. "
                "Consider the credibility score of each source. "
                "Do not rely heavily on low-credibility sources. "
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
                f"Collected evidence:\n"
                f"{json.dumps(evidence_summary, ensure_ascii=False)}"
            )
        }
    ]

    try:
        response = generate_response(
            messages=messages,
            max_tokens=700
        )
    except Exception as error:
        return _fallback_evaluation(
            question,
            f"LLM request failed: {error}"
        )

    try:
        if not isinstance(response, str):
            raise TypeError("LLM response must be a string")

        evaluation = json.loads(response)

        required_fields = [
            "verdict",
            "missing_information",
            "next_searches"
        ]

        for field in required_fields:
            if field not in evaluation:
                raise ValueError(f"Missing field: {field}")

        verdict = evaluation["verdict"].upper()

        if verdict not in ["SUFFICIENT", "INSUFFICIENT"]:
            raise ValueError("Invalid research verdict")

        if not isinstance(evaluation["missing_information"], list):
            raise ValueError("missing_information must be a list")

        if not isinstance(evaluation["next_searches"], list):
            raise ValueError("next_searches must be a list")

        evaluation["verdict"] = verdict

        return evaluation

    except (json.JSONDecodeError, TypeError, ValueError, AttributeError) as error:
        return _fallback_evaluation(
            question,
            f"Response parsing failed: {error}"
        )
