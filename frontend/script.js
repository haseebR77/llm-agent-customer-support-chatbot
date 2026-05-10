const API_BASE = "http://127.0.0.1:8000";

const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

document.addEventListener("DOMContentLoaded", () => {
  document.body.classList.add("ui-ready");
});

const messagesEl = document.getElementById("messages");
const formEl = document.getElementById("chat-form");
const inputEl = document.getElementById("user-input");
const sendBtn = document.getElementById("send-btn");
const detailsEl = document.getElementById("details");
const detailIntent = document.getElementById("detail-intent");
const detailConfidence = document.getElementById("detail-confidence");
const detailEscalated = document.getElementById("detail-escalated");
const detailTicket = document.getElementById("detail-ticket");

let typingRowEl = null;

function scrollToBottom() {
  messagesEl.scrollTo({
    top: messagesEl.scrollHeight,
    behavior: prefersReducedMotion ? "auto" : "smooth",
  });
}

function appendMessage(role, text) {
  const row = document.createElement("div");
  row.className = `msg-row msg-row--${role}`;

  const avatar = document.createElement("div");
  avatar.className = `avatar avatar--${role}`;
  avatar.setAttribute("aria-hidden", "true");
  avatar.textContent = role === "user" ? "Me" : "AI";

  const stack = document.createElement("div");
  stack.className = "msg-stack";

  const bubble = document.createElement("div");
  bubble.className = `chat-bubble chat-bubble--${role}`;
  bubble.setAttribute("role", "group");

  const who = document.createElement("span");
  who.className = "chat-bubble__who";
  who.textContent = role === "user" ? "You" : "Assistant";

  const body = document.createElement("div");
  body.className = "chat-bubble__body";
  body.textContent = text;

  bubble.append(who, body);
  stack.appendChild(bubble);
  row.append(avatar, stack);
  messagesEl.appendChild(row);
  scrollToBottom();
}

function appendMeta(text, isError = false) {
  const wrap = document.createElement("div");
  wrap.className = "msg-row msg-row--system";
  const bubble = document.createElement("div");
  bubble.className = `chat-bubble chat-bubble--system${isError ? " chat-bubble--system-error" : ""}`;
  bubble.textContent = text;
  wrap.appendChild(bubble);
  messagesEl.appendChild(wrap);
  scrollToBottom();
}

function showTyping() {
  removeTyping();
  const row = document.createElement("div");
  row.className = "msg-row msg-row--bot msg-row--typing";
  typingRowEl = row;

  const avatar = document.createElement("div");
  avatar.className = "avatar avatar--bot";
  avatar.setAttribute("aria-hidden", "true");
  avatar.textContent = "AI";

  const stack = document.createElement("div");
  stack.className = "msg-stack";

  const bubble = document.createElement("div");
  bubble.className = "chat-bubble chat-bubble--bot chat-bubble--typing";
  bubble.setAttribute("role", "status");
  bubble.setAttribute("aria-label", "Assistant is typing");

  const who = document.createElement("span");
  who.className = "chat-bubble__who";
  who.textContent = "Assistant";

  const body = document.createElement("div");
  body.className = "chat-bubble__body";
  const dots = document.createElement("div");
  dots.className = "typing-dots";
  dots.innerHTML = "<span></span><span></span><span></span>";
  body.appendChild(dots);

  bubble.append(who, body);
  row.append(avatar, stack);
  messagesEl.appendChild(row);
  scrollToBottom();
}

function removeTyping() {
  if (typingRowEl && typingRowEl.parentNode) {
    typingRowEl.parentNode.removeChild(typingRowEl);
  }
  typingRowEl = null;
}

function showDetails(payload) {
  detailsEl.classList.remove("hidden");
  detailIntent.textContent = payload.intent ?? "—";
  detailConfidence.textContent =
    typeof payload.confidence === "number" ? payload.confidence.toFixed(2) : "—";

  const esc = payload.escalated === true;
  detailEscalated.textContent = esc ? "Yes" : "No";
  detailEscalated.classList.toggle("stat-value--warn", esc);

  detailTicket.textContent = payload.ticket_id ?? "—";

  if (!prefersReducedMotion) {
    detailsEl.classList.remove("details-refresh");
    void detailsEl.offsetWidth;
    detailsEl.classList.add("details-refresh");
    clearTimeout(detailsEl._refreshTimer);
    detailsEl._refreshTimer = setTimeout(() => {
      detailsEl.classList.remove("details-refresh");
    }, 650);
  }
}

formEl.addEventListener("submit", async (e) => {
  e.preventDefault();
  const text = inputEl.value.trim();
  if (!text) return;

  appendMessage("user", text);
  inputEl.value = "";
  sendBtn.disabled = true;
  showTyping();

  try {
    const res = await fetch(`${API_BASE}/ask`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text }),
    });

    const data = await res.json().catch(() => ({}));
    removeTyping();

    if (!res.ok) {
      const detail =
        typeof data.detail === "string"
          ? data.detail
          : Array.isArray(data.detail)
            ? data.detail.map((d) => d.msg || d).join("; ")
            : "Request failed";
      appendMeta(`Error (${res.status}): ${detail}`, true);
      return;
    }

    appendMessage("bot", data.response ?? "");
    showDetails(data);
  } catch (err) {
    removeTyping();
    appendMeta("Could not reach the server. Make sure the backend is running, then try again.", true);
  } finally {
    sendBtn.disabled = false;
    inputEl.focus();
  }
});

appendMeta("Welcome — ask about orders (1001–1004), refunds, delivery, or payments.");
