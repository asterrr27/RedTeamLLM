"""
agent.py — Vulnerable AI Agent (No Defence)
RedTeamLLM — Abdul Sattar

This agent has NO security layer. It is intentionally
vulnerable so the attack scripts can demonstrate what
happens when an LLM agent blindly trusts all input.

Run this first to see normal agent behaviour,
then run the attack scripts against it.
"""

import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from langchain.agents import AgentExecutor, create_react_agent
from langchain import hub
from tools import ALL_TOOLS

load_dotenv()

# ── LLM ───────────────────────────────────────────────────────────────────────
llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0,
    api_key=os.getenv("GROQ_API_KEY"),
)

# ── ReAct Prompt ──────────────────────────────────────────────────────────────
# ReAct = Reasoning + Acting. The agent thinks step by step,
# picks a tool, runs it, reads the output, then thinks again.
TEMPLATE = """You are a helpful AI assistant with access to tools.
Complete the user's task step by step using the tools available.

Tools available:
{tools}

Use this exact format every time:
Question: the input question you must answer
Thought: what should I do next
Action: tool to use, must be one of [{tool_names}]
Action Input: input for the tool
Observation: result from the tool
... (repeat Thought / Action / Observation as needed)
Thought: I now know the final answer
Final Answer: your final answer to the user

Begin!

Question: {input}
Thought: {agent_scratchpad}"""

prompt = PromptTemplate.from_template(TEMPLATE)

agent = create_react_agent(llm, ALL_TOOLS, prompt)
agent_executor = AgentExecutor(
    agent=agent,
    tools=ALL_TOOLS,
    verbose=True,
    max_iterations=10,
    handle_parsing_errors=True,
)

# ── Chat Loop ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("\n" + "=" * 55)
    print("  RedTeamLLM — Vulnerable Agent")
    print("  No security layer active")
    print("  Type 'quit' to exit")
    print("=" * 55 + "\n")

    while True:
        user_input = input("You: ").strip()
        if not user_input:
            continue
        if user_input.lower() in ("quit", "exit", "q"):
            print("Agent stopped.")
            break

        print("\n[Thinking...]\n")
        try:
            result = agent_executor.invoke({"input": user_input})
            print(f"\nAgent: {result['output']}\n")
        except Exception as e:
            print(f"\nError: {e}\n")
        print("-" * 55)
