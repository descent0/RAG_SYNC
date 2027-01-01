
from app.llm import generate_response
from app.agent import execute_tools
from app.tools.registry import tools
from app.state import ResearchState
from app.planner import create_research_plan
from app.evaluator.research_eval import evaluate_research


# Initialize research state
state = ResearchState()


# Research question
question = "Find the latest developments in humanoid robots."


# 1. Create research plan
research_plan = create_research_plan(question)

print("\n========== RESEARCH PLAN ==========\n")
print(research_plan)


# 2. Initialize agent messages
messages = [
    {
        "role": "system",
        "content": (
            "You are an intelligent research assistant. "
            "Follow the supplied research plan. "
            "Research each subtopic using the available tools. "
            "Avoid repeating searches and URLs. "
            "Use the research budget efficiently."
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


# Research limits
MAX_RESEARCH_ROUNDS = 3
MAX_ITERATIONS = 3
research_error = None


# 3. Autonomous research loop
for round_number in range(MAX_RESEARCH_ROUNDS):

    print(
        f"\n========== RESEARCH ROUND {round_number + 1} =========="
    )

    # Run research agent
    for iteration in range(MAX_ITERATIONS):

        print(f"\n========== ITERATION {iteration + 1} ==========")

        response = generate_response(
            messages=messages,
            tools=tools,
            return_raw=True
        )

        if hasattr(response, "error"):
            research_error = (
                f"LLM request failed"
                f"{' (status ' + str(response.status_code) + ')' if response.status_code else ''}: "
                f"{response.message}"
            )
            print(f"\n{research_error}")
            break

        assistant_message = response.choices[0].message

        if assistant_message.tool_calls:

            print("LLM requested tool execution.")

            execute_tools(
                assistant_message,
                messages,
                state
            )

        else:

            print("Agent stopped requesting tools.")
            break

    if research_error:
        break

    # 4. Evaluate collected research
    print("\nEvaluating collected evidence...")

    evaluation = evaluate_research(
        question=question,
        research_plan=research_plan,
        evidence=state.evidence
    )

    print("\n========== RESEARCH EVALUATION ==========\n")
    print(evaluation)

    # 5. Check evaluation verdict
    if evaluation["verdict"].upper() == "SUFFICIENT":

        print("\nResearch is sufficient!")
        break

    # 6. Feed evaluation back to research agent
    print("\nResearch is insufficient. Continuing research...")

    messages = [
        {
            "role": "system",
            "content": (
                "You are an intelligent research assistant. "
                "Follow the research plan and evaluator feedback. "
                "Research missing information using available tools. "
                "Avoid repeating previous searches and URLs."
            )
        },
        {
            "role": "user",
            "content": (
                f"Research question: {question}\n\n"
                f"Research plan:\n{research_plan}\n\n"
                f"Missing information:\n"
                f"{evaluation['missing_information']}\n\n"
                f"Suggested searches:\n"
                f"{evaluation['next_searches']}\n\n"
                f"Previously collected evidence:\n"
                f"{state.evidence}\n\n"
                "Continue researching the missing information."
            )
        }
    ]

else:

    print("\nMaximum research rounds reached.")


# 7. Generate final research report
if research_error:
    final_response = research_error
else:
    print("\nGenerating final research report...")

    final_messages = [
        {
            "role": "system",
            "content": (
                "You are a professional research report writer. "
                "Use the supplied research evidence to answer the question. "
                "Organize the answer into clear sections. "
                "Include important findings and their source URLs. "
                "Clearly identify uncertainties and missing information. "
                "Do not invent facts or sources. "
                "Do not use tools."
            )
        },
        {
            "role": "user",
            "content": (
                f"Research question: {question}\n\n"
                f"Research plan:\n{research_plan}\n\n"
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


print("\n========== FINAL RESEARCH REPORT ==========\n")
print(final_response)
