# app.py
import os
import tempfile
from pathlib import Path
import streamlit as st
from streamlit_mic_recorder import mic_recorder
from openai import OpenAI
from pydub import AudioSegment
from dotenv import load_dotenv

# Load .env in development (optional)
load_dotenv()

st.set_page_config(page_title="Voice → LLM → Voice", layout="centered")
st.title("Voice → LLM → Voice (Streamlit + OpenAI)")

# Get API key from environment
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    st.warning("Set OPENAI_API_KEY as an environment variable (or in .env) to use OpenAI APIs.")
    st.stop()

# Initialize OpenAI client
client = OpenAI(api_key=OPENAI_API_KEY)

st.markdown("Press the button, speak, stop. We'll transcribe, call the LLM, then speak the reply.")

# Record audio from browser
audio_data = mic_recorder(
    start_prompt="Start recording",
    stop_prompt="Stop recording",
    just_once=True,
    format="webm",   # webm is supported by browsers and accepted by OpenAI audio endpoints
)

if audio_data:
    st.success("Recording captured — sending to speech-to-text...")
    st.audio(audio_data["bytes"])  # play back the recorded audio

    # Save webm bytes to a temporary file
    tmp_dir = Path(tempfile.gettempdir())
    input_audio_path = tmp_dir / f"input_{audio_data['id']}.webm"
    input_audio_path.write_bytes(audio_data["bytes"])

    with st.spinner("Transcribing audio (OpenAI)..."):
        # Use OpenAI speech-to-text model (transcribe)
        # This example uses the "gpt-4o-mini-transcribe" family. Change model if desired.
        with open(input_audio_path, "rb") as af:
            # Using client.audio.transcriptions.create(...) style
            transcript_resp = client.audio.transcriptions.create(
                model="gpt-4o-mini-transcribe",
                file=af
            )
        transcribed_text = transcript_resp.text if hasattr(transcript_resp, "text") else transcript_resp["text"]

    st.subheader("Transcript")
    st.write(transcribed_text)

    # Let user edit / confirm the prompt sent to LLM
    st.subheader("Prompt to LLM (editable)")
    prompt = st.text_area("Edit prompt before sending to LLM:", value=transcribed_text, height=120)

    if st.button("Send to LLM and speak reply"):
        with st.spinner("Calling LLM and generating speech..."):
            # Call the LLM (chat or completion)
            # Example with a single-turn chat-like call:
            # You can swap to conversational usage or system messages as needed.
            response = client.responses.create(
                model="gpt-4o-mini",
                input=prompt,
                max_output_tokens=800
            )
            # Extract text output (adjust depending on client response shape)
            # Newer OpenAI client often returns response.output[0].content[0].text or .content
            # We'll try safe extraction:
            reply_text = ""
            try:
                # prefer a simple path if available
                # response.output may be a list of message parts
                if hasattr(response, "output") and len(response.output) > 0:
                    # each item might have 'content' list of dicts with 'text'
                    for item in response.output:
                        if isinstance(item, dict) and "content" in item:
                            for c in item["content"]:
                                if isinstance(c, dict) and "text" in c:
                                    reply_text += c["text"]
                                elif isinstance(c, str):
                                    reply_text += c
                elif isinstance(response, dict) and "output_text" in response:
                    reply_text = response["output_text"]
                else:
                    # fallback to string form
                    reply_text = str(response)
            except Exception:
                reply_text = str(response)

            if not reply_text:
                reply_text = "(no textual reply received)"

            st.subheader("LLM reply")
            st.write(reply_text)

            # Convert reply to speech using OpenAI TTS
            # We'll request the TTS model and write audio to file
            out_audio_path = tmp_dir / f"reply_{audio_data['id']}.mp3"

            # Create speech using TTS model (gpt-4o-mini-tts)
            # The method used below (client.audio.speech.create) is compatible with the 'OpenAI' client.
            try:
                tts_resp = client.audio.speech.create(
                    model="gpt-4o-mini-tts",
                    voice="alloy",          # optional — some voices available; change as desired
                    input=reply_text
                )
                # tts_resp may contain binary audio bytes (attribute may differ by client kit)
                # Try writing bytes to file
                if hasattr(tts_resp, "audio") and isinstance(tts_resp.audio, (bytes, bytearray)):
                    out_audio_path.write_bytes(tts_resp.audio)
                elif isinstance(tts_resp, dict) and "audio" in tts_resp:
                    out_audio_path.write_bytes(tts_resp["audio"])
                else:
                    # Some SDKs return a streaming response; try reading .read() if file-like
                    try:
                        out_audio_path.write_bytes(tts_resp.read())
                    except Exception:
                        st.error("Could not save TTS audio — unexpected response format.")
                        st.stop()
            except Exception as e:
                st.error(f"TTS request failed: {e}")
                st.stop()

            # Play TTS audio
            st.audio(out_audio_path.read_bytes())

            # Offer download
            st.markdown(f"[Download reply audio]({out_audio_path})")
