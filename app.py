
from flask import Flask, request, render_template_string, Response, stream_with_context
import requests
import json

app = Flask(__name__)

MODEL = "priyanka-ai"
OLLAMA_URL = "http://localhost:11434/api/chat"

HTML = r"""
<!DOCTYPE html>
<html>
<head>
<title>PRIYANKA AI</title>
<meta name="viewport" content="width=device-width, initial-scale=1">

<style>
* { box-sizing: border-box; margin: 0; padding: 0; }

body {
    font-family: Arial, sans-serif;
    background: white;
    color: #202123;
    height: 100vh;
    overflow: hidden;
}

.sidebar {
    position: fixed;
    left: 0;
    top: 0;
    width: 260px;
    height: 100vh;
    background: #f7f7f8;
    padding: 22px 15px;
    border-right: 1px solid #eee;
    overflow-y: auto;
}

.logo {
    font-size: 23px;
    font-weight: bold;
    margin: 5px 0 30px;
}

.new-chat {
    width: 100%;
    padding: 14px;
    border: 1px solid #ddd;
    border-radius: 25px;
    background: white;
    cursor: pointer;
    font-size: 15px;
}

.recent-title {
    margin-top: 30px;
    font-weight: bold;
    font-size: 14px;
}

.recent-item {
    padding: 12px;
    margin-top: 5px;
    font-size: 14px;
    border-radius: 10px;
    cursor: pointer;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.recent-item:hover,
.recent-item.active {
    background: #e5e5e5;
}

.main {
    margin-left: 260px;
    height: 100vh;
    display: flex;
    flex-direction: column;
}

.welcome {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    padding: 20px;
}

.welcome h1 {
    font-size: 30px;
    margin-bottom: 25px;
}

.welcome h2 {
    font-size: 25px;
    margin-bottom: 12px;
}

.welcome p {
    color: #777;
    margin-bottom: 30px;
}

.suggestions {
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 10px;
    max-width: 550px;
}

.suggestion {
    border: 1px solid #ddd;
    background: white;
    border-radius: 25px;
    padding: 13px 17px;
    cursor: pointer;
}

.chat-area {
    flex: 1;
    overflow-y: auto;
    padding: 20px 8%;
    display: none;
    flex-direction: column;
}

.message {
    display: block;
    width: fit-content;
    max-width: 75%;
    margin: 18px 0;
    line-height: 1.6;
    font-size: 16px;
    white-space: pre-wrap;
    overflow-wrap: anywhere;
}

.user-message {
    background: #f2f2f2;
    padding: 13px 18px;
    border-radius: 20px;
    align-self: flex-end;
    text-align: left;
}

.ai-message {
    background: transparent;
    padding: 12px 5px;
    align-self: flex-start;
    text-align: left;
}

.composer-area {
    padding: 15px 5% 28px;
    flex-shrink: 0;
}

.composer {
    max-width: 950px;
    margin: auto;
    min-height: 65px;
    border: 1px solid #ddd;
    border-radius: 35px;
    display: flex;
    align-items: center;
    padding: 8px 12px;
    gap: 10px;
    background: #f7f7f7;
}

.composer button {
    border: none;
    cursor: pointer;
    flex-shrink: 0;
}

.plus-button, .mic-button, .send-button, .voice-button, .stop-voice-button {
    width: 42px;
    height: 42px;
    border-radius: 50%;
}

.plus-button {
    font-size: 24px;
    background: #e9e9e9;
}

#messageInput {
    flex: 1;
    min-width: 0;
    border: none;
    outline: none;
    background: transparent;
    font-size: 16px;
}

.mic-button {
    background: transparent;
    font-size: 21px;
}

.voice-button {
    background: #2563eb;
    color: white;
    font-size: 21px;
}

.send-button {
    background: #202123;
    color: white;
    font-size: 20px;
    display: none;
}

.stop-voice-button {
    background: #fee2e2;
    color: #991b1b;
    font-size: 18px;
    display: none;
}

.stop-voice-button.visible {
    display: block;
}

.file-info, .status {
    max-width: 950px;
    margin: 8px auto;
    padding-left: 12px;
    color: #777;
    font-size: 13px;
}

@media(max-width:700px) {
    .sidebar {
        width: 75px;
        padding: 12px 7px;
    }
    .logo { font-size: 12px; overflow-wrap: anywhere; }
    .new-chat { font-size: 11px; padding: 8px 2px; }
    .recent-title { display: none; }
    .recent-item { font-size: 0; padding: 10px 5px; }
    .recent-item:before { content: "💬"; font-size: 15px; }
    .main { margin-left: 75px; }
    .welcome h1 { font-size: 23px; }
    .composer-area { padding: 12px 8px; }
    .composer { gap: 5px; }
    #messageInput { font-size: 14px; }
    .chat-area {
        padding: 10px;
        flex-direction: column;
    }
    .message {
        max-width: 88%;
        font-size: 15px;
    }
    .user-message {
        align-self: flex-end;
    }
    .ai-message {
        align-self: flex-start;
    }
}
</style>
</head>

<body>

<aside class="sidebar">
    <div class="logo">✦ PRIYANKA AI</div>

    <button class="new-chat" onclick="newChat()">
        ＋ New Chat
    </button>

    <div class="recent-title">Recent Chats</div>
    <div id="recentList"></div>
</aside>

<main class="main">

    <section class="welcome" id="welcome">
        <h1>What's on your mind today?</h1>
        <h2>✦ PRIYANKA AI</h2>
        <p>Your personal AI assistant</p>

        <div class="suggestions">
            <button class="suggestion"
            onclick="useSuggestion('Teach me something interesting')">
                🎓 Learn something
            </button>

            <button class="suggestion"
            onclick="useSuggestion('Help me with Python coding')">
                💻 Coding help
            </button>

            <button class="suggestion"
            onclick="useSuggestion('Give me AI project ideas')">
                💡 Project ideas
            </button>
        </div>
    </section>

    <section class="chat-area" id="chatArea"></section>

    <div class="composer-area">
        <div class="composer">

            <button class="plus-button"
            onclick="document.getElementById('fileInput').click()">+</button>

            <input type="file" id="fileInput" hidden accept=".txt"
            onchange="handleFile(event)">

            <input id="messageInput"
            placeholder="Message PRIYANKA AI..."
            autocomplete="off">

            <button class="mic-button"
            onclick="startVoice()" title="Ask using microphone">🎤</button>

            <button class="send-button" id="sendButton"
            onclick="sendMessage(false)">↑</button>

            <button class="stop-voice-button" id="stopVoiceButton"
            onclick="stopVoice()" title="Stop voice playback">■</button>
        </div>

        <div class="file-info" id="fileInfo"></div>
        <div class="status" id="status"></div>
    </div>

</main>

<script>
let chats = [];
let currentChatId = null;
let fileText = "";
let busy = false;
let activeVoice = null;

const input = document.getElementById("messageInput");
const sendButton = document.getElementById("sendButton");
const area = document.getElementById("chatArea");
const status = document.getElementById("status");

// SAVE CHATS
function saveChats() {
    localStorage.setItem("priyanka_ai_chats", JSON.stringify(chats));
}

// LOAD PREVIOUS CHATS
function loadChats() {
    try {
        chats = JSON.parse(
            localStorage.getItem("priyanka_ai_chats") || "[]"
        );
        if (!Array.isArray(chats)) chats = [];
    } catch {
        chats = [];
    }
    renderRecent();
}

// CREATE CHAT
function createChat() {
    const chat = {
        id: Date.now().toString(),
        title: "New Chat",
        messages: []
    };

    chats.unshift(chat);
    currentChatId = chat.id;
    saveChats();
    renderRecent();
    return chat;
}

function getCurrentChat() {
    return chats.find(c => c.id === currentChatId);
}

// SHOW RECENT CHATS
function renderRecent() {
    const list = document.getElementById("recentList");
    list.innerHTML = "";

    chats.forEach(chat => {
        const item = document.createElement("div");
        item.className = "recent-item" +
            (chat.id === currentChatId ? " active" : "");

        item.textContent = "💬 " + chat.title;
        item.title = chat.title;
        item.onclick = () => openChat(chat.id);

        list.appendChild(item);
    });
}

// OPEN SELECTED CHAT
function openChat(id) {
    if (busy) return;

    currentChatId = id;
    const chat = getCurrentChat();
    if (!chat) return;

    stopVoice();
    area.innerHTML = "";

    if (chat.messages.length > 0) {
        document.getElementById("welcome").style.display = "none";
        area.style.display = "flex";

        chat.messages.forEach(msg => {
            addMessage(msg.content, msg.role);
        });
    } else {
        area.style.display = "none";
        document.getElementById("welcome").style.display = "flex";
    }

    input.value = "";
    fileText = "";
    document.getElementById("fileInfo").textContent = "";
    sendButton.style.display = "none";
    status.textContent = "";

    renderRecent();
}

// NEW CHAT
function newChat() {
    if (busy) return;

    stopVoice();
    currentChatId = null;
    fileText = "";
    input.value = "";
    area.innerHTML = "";
    area.style.display = "none";

    document.getElementById("welcome").style.display = "flex";
    document.getElementById("fileInfo").textContent = "";
    sendButton.style.display = "none";
    status.textContent = "";

    renderRecent();
}

// SUGGESTIONS
function useSuggestion(text) {
    input.value = text;
    sendMessage(false);
}

// TEXT FILE UPLOAD
async function handleFile(event) {
    const file = event.target.files[0];
    if (!file) return;

    if (!file.name.toLowerCase().endsWith(".txt")) {
        alert("Please upload a TXT file.");
        return;
    }

    fileText = await file.text();
    document.getElementById("fileInfo").textContent =
        "📎 " + file.name;
}

// DISPLAY MESSAGE
function addMessage(text, role) {
    document.getElementById("welcome").style.display = "none";
    area.style.display = "flex";

    const message = document.createElement("div");
    message.className = "message " +
        (role === "user" ? "user-message" : "ai-message");

    message.textContent = role === "assistant"
        ? cleanAssistantText(text)
        : text;
    area.appendChild(message);
    area.scrollTop = area.scrollHeight;

    return message;
}

// Remove Markdown control symbols while preserving readable line structure.
function cleanAssistantText(text) {
    return String(text)
        .replace(/\\([\\`*_{}\[\]()#+\-.!>])/g, "$1")
        .replace(/```[^\n]*\n?/g, "")
        .replace(/`([^`]*)`/g, "$1")
        .replace(/!\[([^\]]*)\]\([^)]+\)/g, "$1")
        .replace(/\[([^\]]+)\]\([^)]+\)/g, "$1")
        .replace(/^\s{0,3}#{1,6}\s+/gm, "")
        .replace(/^[ \t]*[-+*][ \t]+/gm, "• ")
        .replace(/\*\*/g, "")
        .replace(/__/g, "")
        .replace(/~~/g, "")
        .replace(/[*_`]/g, "")
        .replace(/^\s*>\s?/gm, "")
        .trim();
}

// SEND MESSAGE
// false = typed text only
// true = microphone input and voice reply
async function sendMessage(fromVoice = false) {
    if (busy) return;

    const shouldSpeak = fromVoice === true;
    let text = input.value.trim();

    if (!text && !fileText) return;
    if (!text) text = "Please explain the uploaded text file.";

    busy = true;

    stopVoice();

    if (!currentChatId) createChat();

    const chat = getCurrentChat();

    const fullText = fileText
        ? text + "\n\nUploaded file:\n" + fileText
        : text;

    chat.messages.push({ role: "user", content: text });

    if (chat.title === "New Chat") {
        chat.title = text.substring(0, 35);
    }

    addMessage(text, "user");
    renderRecent();
    saveChats();

    input.value = "";
    sendButton.style.display = "none";
    status.textContent = "PRIYANKA AI is thinking...";

    const answerElement = addMessage("", "assistant");
    let answer = "";

    try {
        const response = await fetch("/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                messages: chat.messages.slice(0, -1).concat([
                    { role: "user", content: fullText }
                ]).slice(-6)
            })
        });

        if (!response.ok) {
            throw new Error("Unable to connect to AI.");
        }

        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let buffer = "";

        while (true) {
            const result = await reader.read();
            if (result.done) break;

            buffer += decoder.decode(result.value, { stream: true });

            const lines = buffer.split("\n");
            buffer = lines.pop() || "";

            for (const line of lines) {
                if (!line.startsWith("data:")) continue;

                const data = line.slice(5).trim();
                if (!data || data === "[DONE]") continue;

                const parsed = JSON.parse(data);

                if (parsed.error) throw new Error(parsed.error);

                if (parsed.token) {
                    answer += parsed.token;
                    answerElement.textContent = cleanAssistantText(answer);
                    area.scrollTop = area.scrollHeight;
                }
            }
        }

        if (!answer) throw new Error("AI returned an empty response.");

        answer = cleanAssistantText(answer);
        answerElement.textContent = answer;
        chat.messages.push({
            role: "assistant",
            content: answer
        });

        saveChats();
        renderRecent();

        // SPEECH IS ONLY ALLOWED FOR MICROPHONE REQUESTS.
        if (shouldSpeak === true) {
            speakAnswer(answer);
        }

        fileText = "";
        document.getElementById("fileInfo").textContent = "";
        document.getElementById("fileInput").value = "";
        status.textContent = "";

    } catch (error) {
        answerElement.textContent = "Error: " + error.message;
        status.textContent = "";
        chat.messages.pop();
        saveChats();

    } finally {
        busy = false;
    }
}

// MICROPHONE INPUT
function startVoice() {
    const SpeechRecognition =
        window.SpeechRecognition || window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
        alert("Voice input works best in Google Chrome.");
        return;
    }

    if (busy) return;

    stopVoice();

    const recognition = new SpeechRecognition();
    recognition.lang = "en-IN";
    recognition.continuous = false;
    recognition.interimResults = false;

    status.textContent = "Listening...";

    recognition.onresult = function(event) {
        input.value = event.results[0][0].transcript;
        sendMessage(true);
    };

    recognition.onerror = function() {
        status.textContent = "Microphone permission required.";
    };

    recognition.onend = function() {
        if (!busy) status.textContent = "";
    };

    recognition.start();
}

// VOICE OUTPUT
function speakAnswer(text) {
    if (!("speechSynthesis" in window)) return;

    stopVoice();

    activeVoice = new SpeechSynthesisUtterance(text);
    activeVoice.lang = "en-IN";
    activeVoice.rate = 1;
    activeVoice.onstart = function() {
        document.getElementById("stopVoiceButton")
            .classList.add("visible");
        status.textContent = "Speaking AI response...";
    };
    activeVoice.onend = function() {
        activeVoice = null;
        document.getElementById("stopVoiceButton")
            .classList.remove("visible");
        if (!busy) status.textContent = "";
    };
    activeVoice.onerror = function() {
        activeVoice = null;
        document.getElementById("stopVoiceButton")
            .classList.remove("visible");
        if (!busy) status.textContent = "";
    };

    window.speechSynthesis.speak(activeVoice);
}

// STOP VOICE PLAYBACK
function stopVoice() {
    if ("speechSynthesis" in window) {
        window.speechSynthesis.cancel();
    }
    activeVoice = null;
    document.getElementById("stopVoiceButton")
        .classList.remove("visible");
}

// TYPING ALWAYS USES TEXT MODE
input.addEventListener("input", function() {
    sendButton.style.display =
        input.value.trim() ? "block" : "none";
});

input.addEventListener("keydown", function(event) {
    if (event.key === "Enter") {
        event.preventDefault();
        sendMessage(false);
    }
});

// INITIALIZE
loadChats();
</script>
</body>
</html>
"""


@app.route("/")
def home():
    return render_template_string(HTML)


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    messages = data.get("messages", [])

    def generate():
        try:
            with requests.post(
                OLLAMA_URL,
                json={
                    "model": MODEL,
                    "messages": messages,
                    "stream": True,
                    "keep_alive": "10m",
                    "options": {
                        "num_ctx": 1024,
                        "num_predict": 128,
                        "temperature": 0.5,
                        "num_thread": 4
                    }
                },
                stream=True,
                timeout=(10, 300)
            ) as response:

                response.raise_for_status()

                for line in response.iter_lines():
                    if not line:
                        continue

                    chunk = json.loads(line)
                    token = chunk.get("message", {}).get("content", "")

                    if token:
                        yield "data: " + json.dumps({
                            "token": token
                        }) + "\n\n"

                    if chunk.get("done"):
                        break

            yield "data: [DONE]\n\n"

        except requests.RequestException as error:
            yield "data: " + json.dumps({
                "error": "Ollama connection failed: " + str(error)
            }) + "\n\n"

        except Exception as error:
            yield "data: " + json.dumps({
                "error": str(error)
            }) + "\n\n"

    return Response(
        stream_with_context(generate()),
        content_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no"
        }
    )


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
        threaded=True
    )
