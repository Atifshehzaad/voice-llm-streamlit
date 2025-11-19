# voice-llm-streamlit
App
Important notes in the code

The code uses streamlit-mic-recorder to capture audio in-browser and return audio bytes (works in deployed apps). 
GitHub

The OpenAI client calls shown use client.audio.transcriptions.create(...) and client.audio.speech.create(...) style calls. APIs and SDK shapes can differ between openai versions — if your installed openai client uses slightly different method names, the docs show the current exact calls. See OpenAI audio docs. 
OpenAI Platform
+1

3) How to set up and run locally

Create a repo and paste the files above.

Create a virtualenv and install:

python -m venv .venv
source .venv/bin/activate      # or .venv\Scripts\activate on Windows
pip install -r requirements.txt


Create a .env file (optional) or set env var:

OPENAI_API_KEY=sk-...


Run locally:

streamlit run app.py


When the browser asks for mic permission, allow it. If you deploy to Streamlit Community Cloud, the mic component should work in most modern browsers. (Browser mic access requires HTTPS and a component that passes audio to the backend — we use a Streamlit custom component for that.) 
Streamlit
+1

4) Deploy to Streamlit Community Cloud

Push your repo to GitHub (public or private).

Go to Streamlit Community Cloud (sign in) -> Your workspace -> Create app.

Choose your GitHub repo, set the branch, and app.py as entrypoint. Set environment variables (OPENAI_API_KEY) under Advanced settings → Secrets.

Click Deploy. Streamlit will install dependencies from requirements.txt and start the app. See Streamlit deployment docs for details. 
Streamlit Docs

5) Troubleshooting & tips

Method names / SDK version: OpenAI’s Python SDK and audio model method names have evolved. If you get AttributeError on client.audio.transcriptions.create or client.audio.speech.create, check the OpenAI docs for your installed SDK version and adapt (examples in official docs). 
OpenAI Platform
+1

If TTS audio fails — fallback: you can use a local TTS like gTTS (Google TTS) as a quick alternative while you confirm the OpenAI TTS call shape. (But the code above attempts to use OpenAI TTS per your request.)

Auth & billing: Using OpenAI audio endpoints incurs usage costs. Keep an eye on your account and quota.

Browser mic on deploy: Some older Streamlit components only work locally. streamlit-mic-recorder is designed to work in deployed environments — test on Community Cloud. If you face mic access problems, try st.audio_input if your Streamlit version supports it. 
GitHub
+1

6) Why I chose these pieces

streamlit-mic-recorder — easy browser mic recorder and returns usable audio bytes for STT; works when deployed. 
GitHub

OpenAI Audio Transcription & TTS models (gpt-4o-mini-transcribe, gpt-4o-mini-tts / gpt-4o-transcribe) — modern audio endpoints for speech→text and text→speech. Check the OpenAI Audio & TTS docs for the exact call signatures your SDK version expects. 
OpenAI Platform
+1

7) Security & production notes

Never commit your API keys to the repo. Use Streamlit Secrets or repository secrets for deployment.

Rate limits and cost: the audio models bill per-minute or per-character. Monitor usage to avoid surprise costs.
