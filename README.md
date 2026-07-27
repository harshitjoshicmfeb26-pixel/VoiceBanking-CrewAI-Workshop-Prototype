# VoicePay AI Banking Assistant

A beginner-friendly same-day workshop prototype built with Python, Streamlit, CrewAI, and ChatOpenAI.

The app accepts a typed banking request, sends it through three CrewAI agents, calls local Python tools that read mock banking data, and shows a clear response in Streamlit.

## What This Prototype Supports

- Balance enquiry
- Recent transaction history
- Fixed deposit details
- Transfer preparation only

Transfer preparation validates the beneficiary and amount, then returns a summary. It does not change the account balance and it does not make a real payment.

## Project Files

- `app.py` - Streamlit user interface
- `crew_setup.py` - CrewAI agents, tasks, and sequential crew
- `banking_tools.py` - Python tools used by the banking operations agent
- `bank_data.py` - mock banking data stored in a Python dictionary
- `requirements.txt` - required Python packages
- `.env.example` - example environment variable file
- `.gitignore` - excludes `.env` and local Python artifacts

## Setup On Windows

Open PowerShell in this project folder:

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

Create your `.env` file:

```powershell
Copy-Item .env.example .env
```

Open `.env` and replace the placeholder with your real OpenAI API key:

```text
OPENAI_API_KEY=your_real_key_here
```

Do not share or commit your `.env` file.

## Run The App

```powershell
streamlit run app.py
```

Streamlit will print a local URL, usually:

```text
http://localhost:8501
```

## Demo Prompts

Try these requests:

- What is my savings account balance?
- Show my last three transactions.
- When will my fixed deposit mature?
- Prepare a transfer of Rs. 5,000 to Rahul Sharma.
- Prepare a transfer of Rs. 70,000 to Rahul Sharma.
- Transfer money to Priya Mehta.
- Book a flight to Delhi.

## Notes For Workshop Explanation

- The data is stored in a Python dictionary, not SQL.
- CrewAI uses exactly three agents: intent classification, banking operations, and response generation.
- The crew runs sequentially with verbose output enabled.
- ChatOpenAI reads `OPENAI_API_KEY` from `.env`.
- No real banking API, login system, payment gateway, or money transfer is included.
