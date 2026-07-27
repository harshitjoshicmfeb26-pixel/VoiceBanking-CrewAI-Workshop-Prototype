"""CrewAI setup for the VoicePay AI Banking Assistant."""

from __future__ import annotations

import os

import crewai_env  # noqa: F401
from crewai import Agent, Crew, LLM, Process, Task
from dotenv import load_dotenv

from banking_tools import (
    get_balance,
    get_fd_details,
    get_recent_transactions,
    prepare_transfer,
)


load_dotenv()


SUPPORTED_SERVICES = (
    "balance enquiry, recent transaction history, fixed deposit details, "
    "and transfer preparation"
)


class MissingOpenAIKeyError(ValueError):
    """Raised when the workshop app cannot find OPENAI_API_KEY."""


def build_llm() -> LLM:
    """Create the workshop LLM using OPENAI_API_KEY from .env."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise MissingOpenAIKeyError(
            "OPENAI_API_KEY is missing. Add it to a .env file before running the app."
        )

    return LLM(
        model="openai/gpt-4o-mini",
        api_key=api_key,
        temperature=0,
    )


def build_crew(user_request: str) -> Crew:
    """Build a three-agent sequential CrewAI workflow for one banking request."""
    llm = build_llm()

    intent_agent = Agent(
        role="Intent Classification Agent",
        goal=(
            "Classify the customer request as one of: balance_enquiry, "
            "transaction_history, fd_details, transfer_preparation, or unknown."
        ),
        backstory=(
            "You are a careful banking assistant who reads short customer messages "
            "and identifies the banking service they need."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    banking_agent = Agent(
        role="Banking Operations Agent",
        goal="Use local Python banking tools to retrieve or validate mock banking information.",
        backstory=(
            "You work only with mock banking data. You never use real banking APIs, "
            "SQL databases, payment gateways, or web search."
        ),
        tools=[get_balance, get_recent_transactions, get_fd_details, prepare_transfer],
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    response_agent = Agent(
        role="Response Generation Agent",
        goal="Create a concise, customer-friendly banking response.",
        backstory=(
            "You explain banking information in plain language for a same-day "
            "beginner workshop demo."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    classify_task = Task(
        description=(
            "Read this customer request: '{user_request}'.\n"
            "Return only one intent label from this list: balance_enquiry, "
            "transaction_history, fd_details, transfer_preparation, unknown.\n"
            "If the request is about sending, paying, or transferring money, choose "
            "transfer_preparation because this prototype only prepares a transfer summary."
        ),
        expected_output="One intent label.",
        agent=intent_agent,
    )

    operations_task = Task(
        description=(
            "Original customer request: '{user_request}'.\n"
            "Use the intent from the previous task and call exactly the appropriate "
            "local banking tool.\n"
            "Guidance:\n"
            "- balance_enquiry: call get_balance. Use savings unless the user asks for current.\n"
            "- transaction_history: call get_recent_transactions. Respect a requested number like three.\n"
            "- fd_details: call get_fd_details.\n"
            "- transfer_preparation: call prepare_transfer with beneficiary and amount when present.\n"
            "- unknown: do not call a tool; say the request is unsupported and list supported services.\n"
            "For transfer requests, remember this is preparation only and no balance is modified."
        ),
        expected_output="A clear tool result or unsupported-request message.",
        agent=banking_agent,
        context=[classify_task],
    )

    response_task = Task(
        description=(
            "Original customer request: '{user_request}'.\n"
            "Use the intent and banking operation result to write the final answer.\n"
            "Keep it concise, helpful, and beginner-demo friendly.\n"
            f"For unsupported requests, list these services: {SUPPORTED_SERVICES}.\n"
            "For any transfer preparation response, include this exact sentence: "
            "'No real payment has been made.'"
        ),
        expected_output="A concise final response for the Streamlit user.",
        agent=response_agent,
        context=[classify_task, operations_task],
    )

    return Crew(
        agents=[intent_agent, banking_agent, response_agent],
        tasks=[classify_task, operations_task, response_task],
        process=Process.sequential,
        verbose=True,
    )


def process_banking_request(user_request: str) -> str:
    """Run the CrewAI workflow and return the final response text."""
    clean_request = (user_request or "").strip()
    if not clean_request:
        return "Please type a banking request to begin."

    crew = build_crew(clean_request)
    result = crew.kickoff(inputs={"user_request": clean_request})
    return str(result)
