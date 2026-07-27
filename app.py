"""Streamlit app for the VoicePay AI Banking Assistant workshop prototype."""

from __future__ import annotations

import io
import os

from dotenv import load_dotenv
from openai import OpenAI
import streamlit as st

from crew_setup import MissingOpenAIKeyError, process_banking_request


load_dotenv()

st.set_page_config(
    page_title="VoicePay AI Banking Assistant",
    page_icon="VP",
    layout="centered",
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


def main() -> None:
    st.title("VoicePay AI Banking Assistant")
    st.caption("A same-day CrewAI workshop prototype using mock banking data.")

    with st.sidebar:
        st.header("Example prompts")
        for prompt in EXAMPLE_PROMPTS:
            if st.button(prompt, use_container_width=True):
                st.session_state["request_text"] = prompt

        st.divider()
        st.info(
            "Prototype only: this app uses a Python dictionary with mock banking data. "
            "It has no login, no real banking API, and no payment gateway."
        )

    st.warning(
        "Demo disclaimer: transfer requests only prepare and validate a summary. "
        "No real payment is made."
    )

    user_request = st.text_input(
        "Type your banking request",
        key="request_text",
        placeholder="Example: Show my recent transactions.",
    )

    audio_file = None
    transcribed_text = st.session_state.get("transcribed_text", "")

    # Streamlit audio capture is optional and may not exist in older versions.
    if hasattr(st, "audio_input"):
        audio_file = st.audio_input("Optional voice note")
        if transcribed_text:
            st.subheader("Transcribed text")
            st.write(transcribed_text)
    else:
        st.caption("Voice input is unavailable in this Streamlit version.")

    if st.button("Process Request", type="primary"):
        request_text = user_request.strip()

        if audio_file is not None:
            try:
                with st.spinner("Transcribing your voice note..."):
                    transcribed_text = transcribe_audio(audio_file)
                    st.session_state["transcribed_text"] = transcribed_text
            except MissingOpenAIKeyError as exc:
                st.error(str(exc))
                st.info("Create a .env file and add OPENAI_API_KEY before using voice input.")
                return
            except Exception as exc:
                st.error("Could not transcribe the voice note. Your typed request is still safe.")
                st.exception(exc)
                if not request_text:
                    return

            if transcribed_text:
                st.subheader("Transcribed text")
                st.write(transcribed_text)
                if not request_text:
                    request_text = transcribed_text

        if not request_text:
            st.error(
                "Please type a request or record a voice note, such as "
                "'What is my savings account balance?'"
            )
            return

        try:
            with st.spinner("CrewAI agents are processing your request..."):
                response = process_banking_request(request_text)
        except MissingOpenAIKeyError as exc:
            st.error(str(exc))
            st.info("Create a .env file and add OPENAI_API_KEY before running the demo.")
            return
        except Exception as exc:
            st.error("Something went wrong while processing the request.")
            st.exception(exc)
            return

        st.subheader("Response")
        st.write(response)


if __name__ == "__main__":
    main()
