
from app.llm import generate_response
from app.agent import execute_tools
from app.tools.registry import tools
from app.state import ResearchState


state = ResearchState()

from app.planner import create_research_plan

question = "Find the latest developments in humanoid robots."

research_plan = create_research_plan(question)

print("\n========== RESEARCH PLAN ==========\n")
print(research_plan)


messages = [
    {
        "role": "system",
        "content": (
            "You are an intelligent research assistant. "
            "Follow the supplied research plan. "
            "Research each subtopic using the available tools. "
            "Avoid duplicate searches and URLs. "
            "Use the research budget efficiently. "
            "When sufficient evidence is collected, provide a comprehensive answer."
        )
    },
    {
        "role": "user",
        "content": (
            f"Research question: {question}\n\n"
            f"Research plan:\n{research_plan}"
        )
    }
]

MAX_ITERATIONS = 3


# Agent loop
for iteration in range(MAX_ITERATIONS):

    print(f"\n========== ITERATION {iteration + 1} ==========")

    response = generate_response(
        messages=messages,
        tools=tools,
        return_raw=True
    )

    assistant_message = response.choices[0].message

    if assistant_message.tool_calls:

        print("LLM requested tool execution.")

        execute_tools(
            assistant_message,
            messages,
            state
        )

    else:

        print("\n========== FINAL RESEARCH ANSWER ==========\n")
        print(assistant_message.content)

        break

else:

    print("\nMaximum iterations reached.")
    print("Generating final research answer...")

    print()
    print("STATE",state.evidence)

    # Use evidence stored in ResearchState
    final_messages = [
        {
            "role": "system",
            "content": (
                "You are a research report writer. "
                "Use the supplied research evidence to answer the question. "
                "Do not use tools. "
                "Clearly identify uncertainties and missing information."
            )
        },
        {
            "role": "user",
            "content": (
                "Research question: Find the latest developments "
                "in humanoid robots.\n\n"
                "Collected research evidence:\n"
                + "\n\n".join(
                    str(item) for item in state.evidence
                )
            )
        }
    ]

    final_response = generate_response(
        messages=final_messages,
        max_tokens=2000
    )

    print("\n========== FINAL RESEARCH ANSWER ==========\n")
    print(final_response)
