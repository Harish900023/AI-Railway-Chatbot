// ===============================
// THEME HANDLER
// ===============================
window.addEventListener("load", () => {
    const savedTheme = localStorage.getItem("theme");
    if (savedTheme === "dark") {
        document.body.classList.add("dark");
        document.getElementById("themeToggle").innerText = "☀️";
    }
});

function toggleTheme() {
    document.body.classList.toggle("dark");

    const isDark = document.body.classList.contains("dark");
    localStorage.setItem("theme", isDark ? "dark" : "light");

    document.getElementById("themeToggle").innerText = isDark ? "☀️" : "🌙";
}

window.addEventListener("load", () => {
    setTimeout(() => {
        document.getElementById("splash").style.display = "none";
        document.getElementById("app").classList.remove("hidden");
    }, 3000); // 3 seconds
});

const sendSound = new Audio("/static/sounds/send.mp3");
const replySound = new Audio("/static/sounds/reply.mp3");

// ===============================
// Send Message
// ===============================
function sendMessage(fromVoice = false) {
    const input = document.getElementById("userInput");
    const message = input.value.trim();
    if (message === "") return;

    // User action → sound allowed
    playSendSound();
    addUserMessage(message);

    if (!fromVoice) input.value = "";

    const loaderId = addLoader();

    fetch("/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message })
    })
    .then(res => res.json())
    .then(data => {
        removeLoader(loaderId);

        // Reply sound (still allowed, chained to user action)
        playReplySound();
        addBotMessage(data.reply);
    })
    .catch(() => {
        removeLoader(loaderId);
        addBotMessage("⚠️ Server error. Please try again.");
    });
}

// ===============================
// USER MESSAGE
// ===============================
function addUserMessage(text) {
    const chat = document.getElementById("chatMessages");
    const div = document.createElement("div");
    div.className = "message user";
    div.innerText = text;
    chat.appendChild(div);
    chat.scrollTop = chat.scrollHeight;
}

// ===============================
// BOT MESSAGE
// ===============================
function addBotMessage(html) {
    const chat = document.getElementById("chatMessages");
    const div = document.createElement("div");
    div.className = "message bot";
    div.innerHTML = html;
    chat.appendChild(div);
    chat.scrollTop = chat.scrollHeight;
}

// ===============================
// LOADER
// ===============================
function addLoader() {
    const chat = document.getElementById("chatMessages");
    const div = document.createElement("div");
    const id = "loader-" + Date.now();

    div.className = "message bot";
    div.id = id;
    div.innerHTML = `
        <div class="loader">
            <span></span><span></span><span></span>
            <span>Checking railway system...</span>
        </div>
    `;

    chat.appendChild(div);
    chat.scrollTop = chat.scrollHeight;
    return id;
}

function removeLoader(id) {
    const loader = document.getElementById(id);
    if (loader) loader.remove();
}

// ===============================
// SOUND FUNCTIONS
// ===============================
function playSendSound() {
    sendSound.currentTime = 0;
    sendSound.play().catch(() => {});
}

function playReplySound() {
    replySound.currentTime = 0;
    replySound.play().catch(() => {});
}

// ===============================
// VOICE INPUT
// ===============================
function startVoice() {
    const SpeechRecognition =
        window.SpeechRecognition || window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
        alert("Voice recognition not supported");
        return;
    }

    const recognition = new SpeechRecognition();
    recognition.lang = "en-US";

    recognition.onresult = function (event) {
        const transcript = event.results[0][0].transcript;
        document.getElementById("userInput").value = transcript;
        sendMessage(true);
    };

    recognition.start();
}

// ===============================
// ABOUT US MODAL
// ===============================
function openAbout() {
    document.getElementById("aboutModal").style.display = "flex";
}

function closeAbout() {
    document.getElementById("aboutModal").style.display = "none";
}
