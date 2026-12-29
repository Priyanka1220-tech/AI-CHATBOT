
import streamlit as st
import requests
import tempfile
import os
from gtts import gTTS
from streamlit_mic_recorder import speech_to_text

# PAGE SETTINGS
st.set_page_config(
    page_title="PRIYANKA AI",
    page_icon="✦",
    layout="wide"
)

# DESIGN
st.markdown("""
<style>
.stApp {
    background: white;
    color: #202123;
}

[data-testid="stSidebar"] {
    background: #f7f7f8;
    border-right: 1px solid #e5e5e5;
}

.brand {
    font-size: 23px;
    font-weight: bold;
    color: #202123;
}

.main-title {
    text-align: center;
    font-size: 32px;
    font-weight: 600;
    color: #202123;
    margin-top: 130px;
    margin-bottom: 35px;
}

.subtitle {
    text-align: center;
    color: #777;
}

.stButton button {
    border-radius: 18px;
    background: white;
    color: #202123;
    border: 1px solid #dddddd;
}

.stTextInput input {
    border-radius: 25px;
    background: #f4f4f4;
    color: #202123;
    border: 1px solid #dddddd;
}

div[data-testid="stChatMessage"]:has(> [data-testid="stChatMessageAvatarUser"]) {
    justify-content: flex-end;
}

div[data-testid="stChatMessage"]:has(> [data-testid="stChatMessageAvatarUser"])
> [data-testid="stChatMessageContent"] {
    flex: 0 1 auto;
    width: fit-content;
    max-width: calc(100% - 4rem);
    margin: 0;
    text-align: right;
}

div[data-testid="stChatMessage"]:has(> [data-testid="stChatMessageAvatarUser"])
[data-testid="stMarkdownContainer"] {
    text-align: right;
}

footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)


# SESSION DATA
if "messages" not in st.session_state:
    st.session_state.messages = []

if "file_context" not in st.session_state:
    st.session_state.file_context = ""

if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None


# SIDEBAR
with st.sidebar:

    st.markdown(
        "<div class='brand'>✦ PRIYANKA AI</div>",
        unsafe_allow_html=True
    )

    st.write("")

    if st.button("＋ New Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.file_context = ""
        st.session_state.pending_prompt = None
        st.rerun()

    st.write("")
    st.markdown("🖼️ Images")
    st.markdown("📚 Library")
    st.markdown("🔌 Plugins")

    st.write("")
    st.markdown("### Projects")
    st.caption("No projects")

    st.write("")
    st.markdown("### Recents")

    for msg in st.session_state.messages:
        if msg["role"] == "user":
            st.caption("💬 " + msg["content"][:35])


# WELCOME SCREEN
if not st.session_state.messages:

    st.markdown(
        "<div class='main-title'>What's on your mind today?</div>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<h3 style='text-align:center;color:#202123;'>✦ PRIYANKA AI</h3>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<p class='subtitle'>Your personal AI assistant</p>",
        unsafe_allow_html=True
    )

    st.write("")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("🎓 Learn something"):
            st.session_state.pending_prompt = "Teach me something interesting."
            st.rerun()

        if st.button("💡 Project ideas"):
            st.session_state.pending_prompt = "Give me AI project ideas."
            st.rerun()

    with col2:
        if st.button("💻 Coding help"):
            st.session_state.pending_prompt = "Help me with Python coding."
            st.rerun()

        if st.button("✍️ Write or edit"):
            st.session_state.pending_prompt = "Help me write something."
            st.rerun()


# CHAT HISTORY
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])


# MESSAGE COMPOSER
st.write("")

upload_col, message_col, voice_col, send_col = st.columns(
    [0.7, 5, 1.2, 0.8],
    vertical_alignment="bottom"
)

# UPLOAD BUTTON
with upload_col:
    with st.popover("＋"):
        st.markdown("### Add photos & files")

        uploaded_files = st.file_uploader(
            "Upload from computer",
            type=["png", "jpg", "jpeg", "pdf", "txt", "docx"],
            accept_multiple_files=True,
            key="uploads"
        )

        if uploaded_files:
            st.success("Files selected")

            for file in uploaded_files:
                st.write("📎", file.name)

                if file.type.startswith("image/"):
                    st.image(file, width=180)

                elif file.name.lower().endswith(".txt"):
                    content = file.getvalue().decode(
                        "utf-8",
                        errors="ignore"
                    )
                    st.session_state.file_context += (
                        "\nFile: " + file.name + "\n" + content
                    )

                else:
                    st.info(
                        "File selected. Text extraction for this "
                        "file type is not enabled yet."
                    )


# MESSAGE INPUT
with message_col:
    user_text = st.text_input(
        "Message",
        placeholder="Message PRIYANKA AI...",
        label_visibility="collapsed",
        key="message_box"
    )


# VOICE BUTTON
with voice_col:
    voice_text = speech_to_text(
        language="en",
        start_prompt="🎤",
        stop_prompt="⏹",
        key="voice_button"
    )


# SEND BUTTON
with send_col:
    send_clicked = st.button("↑", use_container_width=True)


# CHOOSE MESSAGE
prompt = None
voice_prompt = False

if st.session_state.pending_prompt:
    prompt = st.session_state.pending_prompt
    st.session_state.pending_prompt = None

elif voice_text:
    prompt = voice_text
    voice_prompt = True

elif send_clicked and user_text.strip():
    prompt = user_text.strip()


# SEND TO OLLAMA
if prompt:

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    # Include extracted text file content
    api_messages = st.session_state.messages[-6:].copy()

    if st.session_state.file_context:
        api_messages[-1] = {
            "role": "user",
            "content": (
                prompt
                + "\n\nUploaded file content:\n"
                + st.session_state.file_context
            )
        }

    with st.chat_message("assistant"):

        with st.spinner("PRIYANKA AI is thinking..."):

            try:
                response = requests.post(
                    "http://localhost:11434/api/chat",
                    json={
                        "model": "priyanka-ai",
                        "messages": api_messages,
                        "stream": False,
                        "keep_alive": "10m",
                        "options": {
                            "num_ctx": 2048,
                            "num_predict": 256,
                            "temperature": 0.7
                        }
                    },
                    timeout=300
                )

                response.raise_for_status()

                answer = response.json()["message"]["content"]

            except requests.RequestException:
                answer = (
                    "Unable to connect to Ollama. "
                    "Please check that Ollama is running "
                    "and priyanka-ai is installed."
                )

            st.markdown(answer)

            # Only microphone requests receive spoken replies.
            if voice_prompt and not answer.startswith("Unable to connect"):

                try:
                    audio = gTTS(text=answer, lang="en")

                    with tempfile.NamedTemporaryFile(
                        delete=False,
                        suffix=".mp3"
                    ) as file:
                        audio_path = file.name

                    audio.save(audio_path)

                    st.audio(
                        audio_path,
                        format="audio/mp3",
                        autoplay=True
                    )

                    os.remove(audio_path)

                except Exception:
                    st.info("Voice reply is unavailable.")

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })

    st.rerun()
