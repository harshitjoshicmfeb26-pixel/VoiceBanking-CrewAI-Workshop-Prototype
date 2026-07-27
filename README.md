# VoiceBanking CrewAI Workshop Prototype

A beginner-friendly banking assistant prototype built for a same-day CrewAI workshop. The app lets a user type or record a banking request, transcribes voice input with OpenAI, routes the request through a three-agent CrewAI workflow, and returns a clear response in a polished Streamlit interface.

This project uses only mock banking data stored in a Python dictionary. It does not connect to a real bank, database, payment gateway, or login system.

## Overview

VoiceBanking AI Assistant demonstrates how CrewAI agents can collaborate on a practical customer-service workflow:

1. Understand the user's banking request.
2. Retrieve or validate information from local mock banking tools.
3. Generate a concise customer-friendly response.

The prototype is designed for live workshops, classroom demos, and beginner AI agent projects.

## Features

- Text-based banking request input.
- Optional voice recording through Streamlit audio input.
- OpenAI speech-to-text transcription for voice requests.
- Mock balance enquiry for savings and current accounts.
- Recent transaction history lookup.
- Fixed deposit details lookup.
- Transfer preparation and validation only.
- Clear reminder that no real payment is made.
- Professional Streamlit banking-style UI.
- Sidebar with supported services and demo prompts.
- Sequential CrewAI workflow using exactly three agents.

## Tech Stack

- Python
- Streamlit
- CrewAI
- CrewAI `LLM` with OpenAI model configuration
- OpenAI API through `OPENAI_API_KEY`
- OpenAI audio transcription
- `python-dotenv`
- Python dictionary mock banking data

## Architecture

```text
User text or voice input
        |
        v
Streamlit UI
        |
        |-- Voice input only: OpenAI transcription
        |
        v
Plain text banking request
        |
        v
CrewAI sequential workflow
        |
        |-- Intent Classification Agent
        |-- Banking Operations Agent
        |-- Response Generation Agent
        |
        v
Streamlit response card
```

The CrewAI workflow receives text only. Raw audio is never sent to CrewAI.

## Folder Structure

```text
VoicePay-CrewAI/
|-- app.py              # Streamlit UI, voice input, transcription, and response display
|-- bank_data.py        # Mock customer, account, transaction, and fixed deposit data
|-- banking_tools.py    # CrewAI tools for mock banking operations
|-- crew_setup.py       # CrewAI agents, tasks, LLM, and sequential crew
|-- crewai_env.py       # Local CrewAI runtime/cache environment setup
|-- requirements.txt    # Python dependencies
|-- .env.example        # Example environment variable file
|-- .gitignore          # Ignored local, Python, Streamlit, and secret files
`-- README.md           # Project documentation
```

## Installation

Open PowerShell in the project folder:

```powershell
cd C:\Users\HARSH\AI_Work\VoicePay-CrewAI
```

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Create a local `.env` file:

```powershell
Copy-Item .env.example .env
```

Add your OpenAI API key to `.env`:

```text
OPENAI_API_KEY=your_openai_api_key_here
```

Do not commit `.env` to GitHub.

## Usage

Start the Streamlit app:

```powershell
streamlit run app.py
```

Open the local URL printed by Streamlit, usually:

```text
http://localhost:8501
```

You can type a banking request, record a voice request, or use an example prompt from the sidebar.

## Example Queries

- What is my savings account balance?
- Show my last three transactions.
- When will my fixed deposit mature?
- Prepare a transfer of Rs. 5,000 to Rahul Sharma.
- Prepare a transfer of Rs. 70,000 to Rahul Sharma.
- Transfer money to Priya Mehta.
- Book a flight to Delhi.

Expected behavior:

- Missing transfer amount: asks the user to provide an amount.
- Insufficient balance: explains that the transfer cannot be prepared.
- Unsupported requests: lists the supported banking services.
- Transfer preparation: validates and summarizes only. No balance is modified.

## CrewAI Workflow

The application uses exactly three CrewAI agents with a sequential process:

```text
Intent Classification Agent
        |
        v
Banking Operations Agent
        |
        v
Response Generation Agent
```

### Intent Classification Agent

Classifies the user request as one of:

- `balance_enquiry`
- `transaction_history`
- `fd_details`
- `transfer_preparation`
- `unknown`

### Banking Operations Agent

Calls the appropriate local Python tool:

- `get_balance(account_type="savings")`
- `get_recent_transactions(limit=5)`
- `get_fd_details()`
- `prepare_transfer(beneficiary, amount)`

### Response Generation Agent

Creates the final customer-friendly response for the Streamlit UI.

## Screenshots

Add screenshots here after running the app locally.

```text
screenshots/
|-- home-page.png
|-- text-request-demo.png
`-- voice-request-demo.png
```

Suggested screenshots:

- Main dashboard with account summary cards.
- A successful balance enquiry.
- A recent transactions response.
- A transfer preparation validation message.

## Future Enhancements

- Add automated tests for banking tool validation.
- Add richer transaction formatting.
- Add optional language selection for transcription.
- Add a workshop slide deck explaining the CrewAI flow.
- Add screenshots and a short demo GIF.
- Add deployment notes for Streamlit Community Cloud.

## License

This project is intended for educational and workshop use. Add your preferred license, such as MIT, before publishing or distributing the repository.
