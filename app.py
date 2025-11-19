import os
import tempfile
import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="Voice LLM App")

st.title("🎤 Voice → LLM → Voice (OpenAI + Streamlit)")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    st.error("Please add OPENAI_API_KEY in Streamlit Secrets.")
    st.stop()

client = OpenAI(api_key=OPENAI_API_KEY)

st.write("Press record, speak, then process with LLM.")

# ⭐ Streamlit's built-in mic input (safe for Cloud!)
audio = st.audio_input("Click to Record Your Voice")

if audio:
    st.success("Audio recorded. Transcribing...")

    # Save recorded audio temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as fp:
        fp.write(audio.getvalue())
        audio_path = fp.name

    # ⭐ Speech → Text
    with st.spinner("Converting speech to text..."):
        with open(audio_path, "rb") as f:
            transcript = client.audio.transcriptions.create(
                model="gpt-4o-mini-transcribe",
                file=f
            )
    text = transcript.text
    st.subheader("Transcription")
    st.write(text)

    # Editable prompt
    prompt = st.text_area("Edit prompt:", text)

    if st.button("Send to LLM & Convert to Voice"):
        with st.spinner("Thinking..."):
            response = client.responses.create(
                model="gpt-4o-mini",
                input=prompt,
                max_output_tokens=500
            )

            # Extract text output
            reply = response.output_text

        st.subheader("LLM Response")
        st.write(reply)

        # ⭐ Text → Speech
        with st.spinner("Generating speech..."):
            speech = client.audio.speech.create(
                model="gpt-4o-mini-tts",
                voice="alloy",
                input=reply
            )

        # Save audio file
        out_path = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3").name
        with open(out_path, "wb") as f:
            f.write(speech)

        st.audio(out_path)
        st.download_button("Download Reply Audio", data=open(out_path, "rb"), file_name="reply.mp3")
