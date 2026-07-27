"""Mock banking data for the VoicePay workshop prototype."""

MOCK_BANK = {
    "customer": {
        "name": "Harshit Joshi",
    },
    "accounts": {
        "savings": {
            "balance": 48500,
            "currency": "INR",
        },
        "current": {
            "balance": 12000,
            "currency": "INR",
        },
    },
    "beneficiaries": [
        "Rahul Sharma",
        "Priya Mehta",
        "Amit Patel",
    ],
    "recent_transactions": [
        {"description": "Salary Credit", "amount": 45000, "type": "credit"},
        {"description": "Electricity Bill", "amount": -2100, "type": "debit"},
        {"description": "Amazon Purchase", "amount": -1499, "type": "debit"},
        {"description": "Rahul Sharma Transfer", "amount": -5000, "type": "debit"},
        {"description": "Interest Credit", "amount": 350, "type": "credit"},
    ],
    "fixed_deposit": {
        "principal": 100000,
        "interest_rate": "7.1%",
        "maturity_date": "15 December 2026",
        "estimated_maturity_amount": 107100,
    },
}
