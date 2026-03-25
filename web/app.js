(() => {
  const el = (id) => document.getElementById(id);

  const nameInput = el("nameInput");
  const connectBtn = el("connectBtn");
  const disconnectBtn = el("disconnectBtn");
  const statusDot = el("statusDot");
  const statusText = el("statusText");
  const messages = el("messages");
  const messageInput = el("messageInput");
  const sendBtn = el("sendBtn");

  let ws = null;

  function setStatus(ok, text) {
    statusText.textContent = text;
    if (ok) statusDot.classList.add("ok");
    else statusDot.classList.remove("ok");
  }

  function setConnected(connected) {
    connectBtn.disabled = connected;
    disconnectBtn.disabled = !connected;
    nameInput.disabled = connected;
    messageInput.disabled = !connected;
    sendBtn.disabled = !connected;
    if (connected) messageInput.focus();
  }

  function appendMessage(text, kind = "normal") {
    const div = document.createElement("div");
    div.className = kind === "system" ? "msg system" : "msg";
    div.textContent = text;
    messages.appendChild(div);
    messages.scrollTop = messages.scrollHeight;
  }

  function buildWsUrl(name) {
    const proto = location.protocol === "https:" ? "wss" : "ws";
    const url = new URL(`${proto}://${location.host}/ws`);
    url.searchParams.set("name", name);
    return url.toString();
  }

  function connect() {
    const name = (nameInput.value || "web").trim() || "web";
    const url = buildWsUrl(name);

    appendMessage(`Connecting as "${name}"...`, "system");
    setStatus(false, "Connecting");
    setConnected(false);

    ws = new WebSocket(url);

    ws.addEventListener("open", () => {
      setStatus(true, "Connected");
      setConnected(true);
      appendMessage("Connected.", "system");
    });

    ws.addEventListener("message", (ev) => {
      const text = typeof ev.data === "string" ? ev.data : "";
      if (!text) return;
      appendMessage(text, "normal");
    });

    ws.addEventListener("close", () => {
      appendMessage("Disconnected.", "system");
      setStatus(false, "Disconnected");
      setConnected(false);
      ws = null;
    });

    ws.addEventListener("error", () => {
      appendMessage("WebSocket error.", "system");
    });
  }

  function disconnect() {
    if (ws) ws.close();
  }

  function send() {
    const msg = (messageInput.value || "").trimEnd();
    if (!msg || !ws || ws.readyState !== WebSocket.OPEN) return;
    ws.send(msg);
    messageInput.value = "";
    messageInput.focus();
  }

  connectBtn.addEventListener("click", connect);
  disconnectBtn.addEventListener("click", disconnect);
  sendBtn.addEventListener("click", send);

  messageInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      e.preventDefault();
      send();
    }
  });

  nameInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      e.preventDefault();
      if (!connectBtn.disabled) connect();
    }
  });

  setStatus(false, "Disconnected");
  setConnected(false);
})();

(() => {
  const el = (id) => document.getElementById(id);

  const nameInput = el("nameInput");
  const connectBtn = el("connectBtn");
  const disconnectBtn = el("disconnectBtn");
  const statusDot = el("statusDot");
  const statusText = el("statusText");
  const messages = el("messages");
  const messageInput = el("messageInput");
  const sendBtn = el("sendBtn");

  let ws = null;

  function setStatus(ok, text) {
    statusText.textContent = text;
    if (ok) statusDot.classList.add("ok");
    else statusDot.classList.remove("ok");
  }

  function setConnected(connected) {
    connectBtn.disabled = connected;
    disconnectBtn.disabled = !connected;
    nameInput.disabled = connected;
    messageInput.disabled = !connected;
    sendBtn.disabled = !connected;
    if (connected) messageInput.focus();
  }

  function appendMessage(text, kind = "normal") {
    const div = document.createElement("div");
    div.className = kind === "system" ? "msg system" : "msg";
    div.textContent = text;
    messages.appendChild(div);
    messages.scrollTop = messages.scrollHeight;
  }

  function buildWsUrl(name) {
    const proto = location.protocol === "https:" ? "wss" : "ws";
    const url = new URL(`${proto}://${location.host}/ws`);
    url.searchParams.set("name", name);
    return url.toString();
  }

  function connect() {
    const name = (nameInput.value || "web").trim() || "web";
    const url = buildWsUrl(name);

    appendMessage(`Connecting as "${name}"...`, "system");
    setStatus(false, "Connecting");
    setConnected(false);

    ws = new WebSocket(url);

    ws.addEventListener("open", () => {
      setStatus(true, "Connected");
      setConnected(true);
      appendMessage("Connected.", "system");
    });

    ws.addEventListener("message", (ev) => {
      const text = typeof ev.data === "string" ? ev.data : "";
      if (!text) return;
      appendMessage(text, "normal");
    });

    ws.addEventListener("close", () => {
      appendMessage("Disconnected.", "system");
      setStatus(false, "Disconnected");
      setConnected(false);
      ws = null;
    });

    ws.addEventListener("error", () => {
      appendMessage("WebSocket error.", "system");
    });
  }

  function disconnect() {
    if (ws) ws.close();
  }

  function send() {
    const msg = (messageInput.value || "").trimEnd();
    if (!msg || !ws || ws.readyState !== WebSocket.OPEN) return;
    ws.send(msg);
    messageInput.value = "";
    messageInput.focus();
  }

  connectBtn.addEventListener("click", connect);
  disconnectBtn.addEventListener("click", disconnect);
  sendBtn.addEventListener("click", send);

  messageInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      e.preventDefault();
      send();
    }
  });

  nameInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      e.preventDefault();
      if (!connectBtn.disabled) connect();
    }
  });

  setStatus(false, "Disconnected");
  setConnected(false);
})();
