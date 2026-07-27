"""Streamlit app for the VoicePay AI Banking Assistant workshop prototype."""

from __future__ import annotations

import html
import io
import os

from dotenv import load_dotenv
from openai import OpenAI
import streamlit as st

from bank_data import MOCK_BANK
from crew_setup import MissingOpenAIKeyError, process_banking_request


load_dotenv()

st.set_page_config(
    page_title="VoiceBanking AI Assistant",
    page_icon="VP",
    layout="wide",
)


EXAMPLE_PROMPTS = [
    "What is my savings account balance?",
    "Show my last three transactions.",
    "When will my fixed deposit mature?",
    "Prepare a transfer of Rs. 5,000 to Rahul Sharma.",
    "Prepare a transfer of Rs. 70,000 to Rahul Sharma.",
    "Transfer money to Priya Mehta.",
    "Book a flight to Delhi.",
]


CUSTOM_CSS = """
<style>
    :root {
        --navy: #071a33;
        --blue: #1d5fd1;
        --blue-soft: #eaf2ff;
        --gold: #caa24a;
        --gold-soft: #fff6df;
        --white: #ffffff;
        --grey-50: #f7f9fc;
        --grey-100: #edf1f7;
        --grey-600: #5e6b7a;
        --success: #0f7a4f;
        --warning: #9a6700;
        --error: #b42318;
    }

    .stApp {
        background:
            linear-gradient(180deg, #f7f9fc 0%, #ffffff 38%, #f7f9fc 100%);
        color: var(--navy);
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1220px;
    }

    section[data-testid="stSidebar"] {
        background: #071a33;
    }

    section[data-testid="stSidebar"] * {
        color: #f7f9fc;
    }

    section[data-testid="stSidebar"] .stButton > button {
        background: rgba(255, 255, 255, 0.08);
        border: 1px solid rgba(255, 255, 255, 0.18);
        color: #ffffff;
        border-radius: 8px;
    }

    .hero {
        background: linear-gradient(135deg, #071a33 0%, #0f3775 62%, #1d5fd1 100%);
        border-radius: 8px;
        padding: 2rem;
        color: #ffffff;
        border: 1px solid rgba(255, 255, 255, 0.14);
        box-shadow: 0 18px 45px rgba(7, 26, 51, 0.18);
    }

    .hero-topline {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1rem;
        flex-wrap: wrap;
        margin-bottom: 0.75rem;
    }

    .hero h1 {
        font-size: 2.4rem;
        line-height: 1.1;
        margin: 0;
        letter-spacing: 0;
    }

    .hero p {
        margin: 0.35rem 0 0;
        color: #dbe8ff;
        font-size: 1.02rem;
    }

    .badge {
        display: inline-flex;
        align-items: center;
        border-radius: 999px;
        background: rgba(202, 162, 74, 0.16);
        color: #ffe5a3;
        border: 1px solid rgba(202, 162, 74, 0.55);
        padding: 0.35rem 0.7rem;
        font-size: 0.82rem;
        font-weight: 700;
        white-space: nowrap;
    }

    .section-title {
        font-size: 1.15rem;
        font-weight: 800;
        margin: 1.4rem 0 0.6rem;
        color: var(--navy);
    }

    .summary-card,
    .workflow-card,
    .input-panel,
    .response-card,
    .status-card {
        background: var(--white);
        border: 1px solid var(--grey-100);
        border-radius: 8px;
        box-shadow: 0 10px 28px rgba(7, 26, 51, 0.07);
    }

    .summary-card {
        padding: 1.1rem 1.15rem;
        border-top: 3px solid var(--blue);
    }

    .summary-label {
        color: var(--grey-600);
        font-size: 0.86rem;
        font-weight: 700;
        text-transform: uppercase;
    }

    .summary-value {
        color: var(--navy);
        font-size: 1.75rem;
        font-weight: 850;
        margin-top: 0.2rem;
    }

    .input-panel {
        padding: 1.25rem;
        margin-top: 0.4rem;
        border-left: 4px solid var(--gold);
    }

    .helper-text {
        color: var(--grey-600);
        margin-top: -0.2rem;
        margin-bottom: 1rem;
    }

    .workflow-card {
        padding: 0.9rem 1rem;
        text-align: center;
        font-weight: 800;
        color: var(--navy);
        min-height: 70px;
        display: flex;
        align-items: center;
        justify-content: center;
        border-bottom: 3px solid var(--gold);
    }

    .workflow-arrow {
        text-align: center;
        color: var(--blue);
        font-size: 1.5rem;
        font-weight: 800;
        padding-top: 1.1rem;
    }

    .status-card {
        padding: 0.85rem 1rem;
        margin-top: 0.75rem;
        color: var(--navy);
        background: var(--blue-soft);
        border-color: #cfe0ff;
    }

    .response-card {
        padding: 1.15rem 1.2rem;
        margin-top: 0.7rem;
        line-height: 1.62;
        white-space: pre-wrap;
    }

    .response-success {
        border-left: 5px solid var(--success);
        background: #f4fbf7;
    }

    .response-warning {
        border-left: 5px solid var(--warning);
        background: var(--gold-soft);
    }

    .response-error {
        border-left: 5px solid var(--error);
        background: #fff5f3;
    }

    .sidebar-label {
        color: #9fb5d4;
        font-size: 0.78rem;
        text-transform: uppercase;
        font-weight: 800;
        margin: 0.85rem 0 0.35rem;
    }

    .sidebar-list {
        margin: 0;
        padding-left: 1.1rem;
        color: #f7f9fc;
    }

    div[data-testid="stTextInput"] input {
        border-radius: 8px;
        border: 1px solid #cdd7e5;
    }

    div[data-testid="stButton"] > button[kind="primary"] {
        background: var(--blue);
        border: 1px solid var(--blue);
        border-radius: 8px;
        font-weight: 800;
    }

    @media (max-width: 760px) {
        .hero {
            padding: 1.35rem;
        }

        .hero h1 {
            font-size: 1.85rem;
        }

        .workflow-arrow {
            padding: 0;
        }
    }
</style>
"""


def get_openai_api_key() -> str:
    """Read the OpenAI API key without ever displaying it."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise MissingOpenAIKeyError(
            "OPENAI_API_KEY is missing. Add it to a .env file before using voice or CrewAI."
        )
    return api_key


def transcribe_audio(audio_file) -> str:
    """Transcribe Streamlit audio input into plain text for the banking request."""
    audio_bytes = audio_file.getvalue()
    audio_stream = io.BytesIO(audio_bytes)
    audio_stream.name = getattr(audio_file, "name", "voicepay_recording.wav")

    client = OpenAI(api_key=get_openai_api_key())
    transcription = client.audio.transcriptions.create(
        model="gpt-4o-mini-transcribe",
        file=audio_stream,
    )
    return transcription.text.strip()


def format_rupee(amount: int | float) -> str:
    """Format mock data amounts for display in the UI."""
    return f"₹{amount:,.0f}"


def render_header() -> None:
    st.markdown(
        """
        <div class="hero">
            <div class="hero-topline">
                <div>
                    <h1>VoiceBanking AI Assistant</h1>
                    <p>CrewAI-powered voice and text banking prototype</p>
                </div>
                <span class="badge">Workshop Prototype</span>
            </div>
            <p>This application uses mock banking data for a safe, same-day workshop demo.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_account_summary() -> None:
    accounts = MOCK_BANK["accounts"]
    fixed_deposit = MOCK_BANK["fixed_deposit"]
    cards = [
        ("Savings Account", accounts["savings"]["balance"]),
        ("Current Account", accounts["current"]["balance"]),
        ("Fixed Deposit", fixed_deposit["principal"]),
    ]

    st.markdown('<div class="section-title">Account summary</div>', unsafe_allow_html=True)
    columns = st.columns(3)
    for column, (label, amount) in zip(columns, cards):
        with column:
            st.markdown(
                f"""
                <div class="summary-card">
                    <div class="summary-label">{label}</div>
                    <div class="summary-value">{format_rupee(amount)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_workflow() -> None:
    st.markdown('<div class="section-title">CrewAI agent workflow</div>', unsafe_allow_html=True)
    first, arrow_one, second, arrow_two, third = st.columns([2.2, 0.35, 2.2, 0.35, 2.2])
    with first:
        st.markdown('<div class="workflow-card">Intent Classification Agent</div>', unsafe_allow_html=True)
    with arrow_one:
        st.markdown('<div class="workflow-arrow">→</div>', unsafe_allow_html=True)
    with second:
        st.markdown('<div class="workflow-card">Banking Operations Agent</div>', unsafe_allow_html=True)
    with arrow_two:
        st.markdown('<div class="workflow-arrow">→</div>', unsafe_allow_html=True)
    with third:
        st.markdown('<div class="workflow-card">Response Generation Agent</div>', unsafe_allow_html=True)


def classify_response_style(text: str) -> str:
    lowered = text.lower()
    warning_terms = [
        "insufficient",
        "cannot be prepared",
        "provide the amount",
        "amount greater than zero",
        "beneficiary not found",
        "missing",
        "not supported",
        "unsupported",
    ]
    if any(term in lowered for term in warning_terms):
        return "warning"
    return "success"


def render_response_card(response: str, style: str = "success") -> None:
    safe_response = html.escape(response)
    st.markdown(
        f'<div class="response-card response-{style}">{safe_response}</div>',
        unsafe_allow_html=True,
    )


def should_show_transactions(request_text: str, response: str) -> bool:
    combined = f"{request_text} {response}".lower()
    return "transaction" in combined


def render_transaction_table() -> None:
    rows = [
        {
            "Description": item["description"],
            "Type": item["type"].title(),
            "Amount": format_rupee(item["amount"]),
        }
        for item in MOCK_BANK["recent_transactions"]
    ]
    st.markdown('<div class="section-title">Recent transactions</div>', unsafe_allow_html=True)
    st.table(rows)


def show_status(message: str) -> None:
    st.markdown(f'<div class="status-card">{html.escape(message)}</div>', unsafe_allow_html=True)


def show_error_card(message: str) -> None:
    render_response_card(message, style="error")


def main() -> None:
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
    render_header()
    render_account_summary()

    with st.sidebar:
        st.markdown('<div class="sidebar-label">Available services</div>', unsafe_allow_html=True)
        st.markdown(
            """
            <ul class="sidebar-list">
                <li>Balance enquiry</li>
                <li>Recent transactions</li>
                <li>Fixed deposit details</li>
                <li>Transfer preparation</li>
            </ul>
            """,
            unsafe_allow_html=True,
        )

        st.markdown('<div class="sidebar-label">Example prompts</div>', unsafe_allow_html=True)
        for prompt in EXAMPLE_PROMPTS:
            if st.button(prompt, use_container_width=True):
                st.session_state["request_text"] = prompt

        st.divider()
        st.markdown('<div class="sidebar-label">Prototype disclaimer</div>', unsafe_allow_html=True)
        st.info(
            "Prototype only: this app uses a Python dictionary with mock banking data. "
            "It has no login, no real banking API, and no payment gateway."
        )

    left, right = st.columns([1.35, 1], gap="large")

    with left:
        st.markdown('<div class="section-title">Ask your banking assistant</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="input-panel"><div class="helper-text">'
            "You can type a request or record a voice request."
            "</div>",
            unsafe_allow_html=True,
        )

        user_request = st.text_input(
            "Text request",
            key="request_text",
            placeholder="Example: Show my recent transactions.",
        )

        audio_file = None
        transcribed_text = st.session_state.get("transcribed_text", "")

        # Streamlit audio capture is optional and may not exist in older versions.
        if hasattr(st, "audio_input"):
            audio_file = st.audio_input("Voice recorder")
            if audio_file is not None:
                show_status("Audio recorded.")
            if transcribed_text:
                st.markdown("**Transcribed text**")
                st.info(transcribed_text)
        else:
            show_status("Voice input is unavailable in this Streamlit version.")

        process_clicked = st.button("Process Request", type="primary", use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        render_workflow()
        st.markdown(
            '<div class="section-title">Prototype note</div>',
            unsafe_allow_html=True,
        )
        st.warning(
            "Transfer requests only prepare and validate a summary. No real payment is made."
        )

    if process_clicked:
        request_text = user_request.strip()

        if audio_file is not None:
            try:
                show_status("Transcribing voice.")
                with st.spinner("Transcribing voice..."):
                    transcribed_text = transcribe_audio(audio_file)
                    st.session_state["transcribed_text"] = transcribed_text
                show_status("Voice transcription completed.")
            except MissingOpenAIKeyError as exc:
                show_error_card(str(exc))
                st.info("Create a .env file and add OPENAI_API_KEY before using voice input.")
                return
            except Exception:
                show_error_card(
                    "Voice transcription failed. Please try recording again or use typed input."
                )
                if not request_text:
                    return

            if transcribed_text:
                st.markdown("**Transcribed text**")
                st.info(transcribed_text)
                if not request_text:
                    request_text = transcribed_text

        if not request_text:
            show_error_card(
                "Please type a request or record a voice note, such as "
                "'What is my savings account balance?'"
            )
            return

        try:
            show_status("CrewAI agents processing request.")
            with st.spinner("CrewAI agents processing request..."):
                response = process_banking_request(request_text)
            show_status("Request completed.")
        except MissingOpenAIKeyError as exc:
            show_error_card(str(exc))
            st.info("Create a .env file and add OPENAI_API_KEY before running the demo.")
            return
        except Exception:
            show_error_card("The request could not be completed. Please check the app setup and try again.")
            return

        st.markdown('<div class="section-title">Assistant response</div>', unsafe_allow_html=True)
        response_style = classify_response_style(response)
        render_response_card(response, response_style)
        if should_show_transactions(request_text, response):
            render_transaction_table()


if __name__ == "__main__":
    main()
