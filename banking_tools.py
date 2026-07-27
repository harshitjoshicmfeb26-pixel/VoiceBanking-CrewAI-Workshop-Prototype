"""CrewAI tools that read from local mock banking data only."""

from __future__ import annotations

from typing import Any

import crewai_env  # noqa: F401
from crewai.tools import tool

from bank_data import MOCK_BANK


def format_inr(amount: int | float) -> str:
    """Return a simple Indian Rupee display string without changing the value."""
    sign = "-" if amount < 0 else ""
    return f"{sign}Rs. {abs(amount):,.0f}"


@tool("get_balance")
def get_balance(account_type: str = "savings") -> dict[str, Any]:
    """Get the available balance for a mock account. Use account_type savings or current."""
    account_key = (account_type or "savings").strip().lower()
    account = MOCK_BANK["accounts"].get(account_key)

    if not account:
        return {
            "status": "error",
            "message": "Account type not found. Available accounts are savings and current.",
        }

    return {
        "status": "success",
        "customer_name": MOCK_BANK["customer"]["name"],
        "account_type": account_key,
        "balance": account["balance"],
        "formatted_balance": format_inr(account["balance"]),
    }


@tool("get_recent_transactions")
def get_recent_transactions(limit: int = 5) -> dict[str, Any]:
    """Get recent mock transactions. Use limit to control how many transactions are returned."""
    try:
        safe_limit = int(limit)
    except (TypeError, ValueError):
        safe_limit = 5

    safe_limit = max(1, min(safe_limit, len(MOCK_BANK["recent_transactions"])))
    transactions = MOCK_BANK["recent_transactions"][:safe_limit]

    return {
        "status": "success",
        "count": len(transactions),
        "transactions": [
            {
                "description": item["description"],
                "amount": item["amount"],
                "formatted_amount": format_inr(item["amount"]),
                "type": item["type"],
            }
            for item in transactions
        ],
    }


@tool("get_fd_details")
def get_fd_details() -> dict[str, Any]:
    """Get fixed deposit details for the mock customer."""
    fd = MOCK_BANK["fixed_deposit"]
    return {
        "status": "success",
        "principal": fd["principal"],
        "formatted_principal": format_inr(fd["principal"]),
        "interest_rate": fd["interest_rate"],
        "maturity_date": fd["maturity_date"],
        "estimated_maturity_amount": fd["estimated_maturity_amount"],
        "formatted_estimated_maturity_amount": format_inr(
            fd["estimated_maturity_amount"]
        ),
    }


@tool("prepare_transfer")
def prepare_transfer(beneficiary: str = "", amount: float = 0) -> dict[str, Any]:
    """Validate and prepare a mock transfer summary. This never moves real or mock money."""
    beneficiary_name = (beneficiary or "").strip()

    try:
        transfer_amount = float(amount)
    except (TypeError, ValueError):
        transfer_amount = 0

    if not beneficiary_name:
        return {
            "status": "error",
            "reason": "missing_beneficiary",
            "message": "Please provide the beneficiary name.",
            "no_payment_message": "No real payment has been made.",
        }

    if beneficiary_name.lower() not in [
        name.lower() for name in MOCK_BANK["beneficiaries"]
    ]:
        return {
            "status": "error",
            "reason": "unknown_beneficiary",
            "message": (
                "Beneficiary not found. Available beneficiaries are Rahul Sharma, "
                "Priya Mehta, and Amit Patel."
            ),
            "no_payment_message": "No real payment has been made.",
        }

    if transfer_amount <= 0:
        return {
            "status": "error",
            "reason": "missing_or_invalid_amount",
            "message": "Please provide a transfer amount greater than zero.",
            "no_payment_message": "No real payment has been made.",
        }

    savings_balance = MOCK_BANK["accounts"]["savings"]["balance"]
    if transfer_amount > savings_balance:
        return {
            "status": "error",
            "reason": "insufficient_balance",
            "message": "The transfer cannot be prepared because the amount exceeds the savings balance.",
            "available_balance": savings_balance,
            "formatted_available_balance": format_inr(savings_balance),
            "requested_amount": transfer_amount,
            "formatted_requested_amount": format_inr(transfer_amount),
            "no_payment_message": "No real payment has been made.",
        }

    canonical_beneficiary = next(
        name
        for name in MOCK_BANK["beneficiaries"]
        if name.lower() == beneficiary_name.lower()
    )

    return {
        "status": "success",
        "beneficiary": canonical_beneficiary,
        "amount": transfer_amount,
        "formatted_amount": format_inr(transfer_amount),
        "from_account": "savings",
        "available_balance": savings_balance,
        "formatted_available_balance": format_inr(savings_balance),
        "message": "Transfer summary prepared successfully.",
        "no_payment_message": "No real payment has been made.",
    }
