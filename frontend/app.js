const API_BASE = window.location.protocol === "file:" ? "http://127.0.0.1:8000" : "";

const sessionIdInput = document.getElementById("sessionIdInput");
const systemPromptInput = document.getElementById("systemPromptInput");
const loadHistoryBtn = document.getElementById("loadHistoryBtn");
const clearSessionBtn = document.getElementById("clearSessionBtn");
const messagesContainer = document.getElementById("messagesContainer");
const chatForm = document.getElementById("chatForm");
const messageInput = document.getElementById("messageInput");
const sendBtn = document.getElementById("sendBtn");
const stopBtn = document.getElementById("stopBtn");
const metricsBody = document.getElementById("metricsBody");
const sseLog = document.getElementById("sseLog");
const clearSseBtn = document.getElementById("clearSseBtn");
const copyLogBtn = document.getElementById("copyLogBtn");

const kpiTurns = document.getElementById("kpiTurns");
const kpiInput = document.getElementById("kpiInput");
const kpiOutput = document.getElementById("kpiOutput");
const kpiCost = document.getElementById("kpiCost");

let currentController = null;
let turnRecords = [];

function getSessionId() {
  const sid = sessionIdInput.value.trim();
  return sid || "demo-01";
}

function clearEmptyState() {
  const empty = messagesContainer.querySelector(".empty-state");
  if (empty) empty.remove();
}

function appendMessage(role, content, isStreaming = false) {
  clearEmptyState();
  const wrapper = document.createElement("div");
  wrapper.className = `msg ${role}${isStreaming ? " streaming" : ""}`;

  const roleEl = document.createElement("div");
  roleEl.className = "msg-role";
  roleEl.textContent = role;

  const bodyEl = document.createElement("div");
  bodyEl.className = "msg-body";
  bodyEl.textContent = content;

  wrapper.appendChild(roleEl);
  wrapper.appendChild(bodyEl);
  messagesContainer.appendChild(wrapper);
  messagesContainer.scrollTop = messagesContainer.scrollHeight;
  return { wrapper, bodyEl };
}

function appendSseLog(text) {
  if (sseLog.textContent === "等待 SSE 连接...") {
    sseLog.textContent = "";
  }
  sseLog.textContent += text + "\n";
  sseLog.scrollTop = sseLog.scrollHeight;
}

function renderMetrics() {
  if (turnRecords.length === 0) {
    metricsBody.innerHTML =
      '<tr class="placeholder-row"><td colspan="6">发送消息后，每轮 usage 会记录在这里</td></tr>';
    kpiTurns.textContent = "0";
    kpiInput.textContent = "0";
    kpiOutput.textContent = "0";
    kpiCost.textContent = "¥0.000000";
    return;
  }

  let totalInput = 0;
  let totalOutput = 0;
  let totalCost = 0;

  metricsBody.innerHTML = turnRecords
    .map((r) => {
      totalInput += r.input_tokens;
      totalOutput += r.output_tokens;
      totalCost += r.cost;
      return `
        <tr>
          <td>#${r.turn}</td>
          <td>${r.input_tokens}</td>
          <td>${r.cache_hit_tokens} / ${r.cache_miss_tokens}</td>
          <td>${r.output_tokens}</td>
          <td>¥${r.cost.toFixed(6)}</td>
          <td>${r.elapsed_ms}ms</td>
        </tr>
      `;
    })
    .join("");

  kpiTurns.textContent = String(turnRecords.length);
  kpiInput.textContent = String(totalInput);
  kpiOutput.textContent = String(totalOutput);
  kpiCost.textContent = `¥${totalCost.toFixed(6)}`;
}

/**
 * 解析单条 SSE 事件块（按 \n\n 切分后的原始文本）
 */
function parseSseBlock(block) {
  let eventName = "message";
  const dataLines = [];

  for (const line of block.split(/\r?\n/)) {
    if (!line || line.startsWith(":")) continue;
    if (line.startsWith("event:")) {
      eventName = line.slice(6).trim();
    } else if (line.startsWith("data:")) {
      dataLines.push(line.slice(5).trimStart());
    }
  }

  return {
    event: eventName,
    data: dataLines.join("\n"),
  };
}

function setStreamingUI(active) {
  sendBtn.disabled = active;
  stopBtn.disabled = !active;
  messageInput.disabled = active;
}

async function loadHistory() {
  const sid = getSessionId();
  try {
    const resp = await fetch(`${API_BASE}/chat/${encodeURIComponent(sid)}/history`);
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    const data = await resp.json();

    messagesContainer.innerHTML = "";
    if (!data.messages || data.messages.length === 0) {
      messagesContainer.innerHTML =
        '<div class="empty-state"><p>当前 Session 在 Redis 中暂无历史记录</p></div>';
    } else {
      for (const msg of data.messages) {
        appendMessage(msg.role, msg.content);
      }
    }
    appendSseLog(`[GET /chat/${sid}/history] 已加载 ${data.count} 条消息`);
  } catch (err) {
    appendSseLog(`[ERROR] 加载历史失败: ${err.message}`);
  }
}

async function clearSession() {
  const sid = getSessionId();
  try {
    const resp = await fetch(`${API_BASE}/chat/${encodeURIComponent(sid)}`, {
      method: "DELETE",
    });
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    messagesContainer.innerHTML =
      '<div class="empty-state"><p>会话已清空，发送消息开始新的多轮对话</p></div>';
    turnRecords = [];
    renderMetrics();
    appendSseLog(`[DELETE /chat/${sid}] 已清空 Redis 会话`);
  } catch (err) {
    appendSseLog(`[ERROR] 清空会话失败: ${err.message}`);
  }
}

async function sendMessage(text) {
  const sid = getSessionId();
  const sysPrompt = systemPromptInput.value.trim();

  appendMessage("user", text);
  const { wrapper, bodyEl } = appendMessage("assistant", "", true);

  currentController = new AbortController();
  setStreamingUI(true);
  appendSseLog(`--- POST /chat (session=${sid}) ---`);

  try {
    const payload = { session_id: sid, message: text };
    if (sysPrompt) payload.system_prompt = sysPrompt;

    const resp = await fetch(`${API_BASE}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
      signal: currentController.signal,
    });

    if (!resp.ok || !resp.body) {
      throw new Error(`HTTP ${resp.status}`);
    }

    const reader = resp.body.getReader();
    const decoder = new TextDecoder("utf-8");
    let buffer = "";

    while (true) {
      const { value, done } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const blocks = buffer.split(/\r?\n\r?\n/);
      buffer = blocks.pop() ?? "";

      for (const block of blocks) {
        if (!block.trim()) continue;
        appendSseLog(block);

        const { event, data } = parseSseBlock(block);
        if (event === "done" || data === "[DONE]") {
          continue;
        }

        if (event === "usage") {
          const usage = JSON.parse(data);
          turnRecords.push(usage);
          renderMetrics();
          continue;
        }

        if (data) {
          const parsed = JSON.parse(data);
          if (parsed.content) {
            bodyEl.textContent += parsed.content;
            messagesContainer.scrollTop = messagesContainer.scrollHeight;
          }
        }
      }
    }
  } catch (err) {
    if (err.name === "AbortError") {
      bodyEl.textContent += "\n\n[已手动停止生成 — 可点右上角“加载 Redis 历史”验证本轮未写入脏数据]";
      appendSseLog("[ABORT] 客户端已主动断开 SSE 连接");
    } else {
      bodyEl.textContent += `\n\n[请求出错: ${err.message}]`;
      appendSseLog(`[ERROR] ${err.message}`);
    }
  } finally {
    wrapper.classList.remove("streaming");
    currentController = null;
    setStreamingUI(false);
    messageInput.focus();
  }
}

chatForm.addEventListener("submit", (e) => {
  e.preventDefault();
  const text = messageInput.value.trim();
  if (!text) return;
  messageInput.value = "";
  sendMessage(text);
});

messageInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    chatForm.requestSubmit();
  }
});

stopBtn.addEventListener("click", () => {
  if (currentController) currentController.abort();
});

loadHistoryBtn.addEventListener("click", loadHistory);
clearSessionBtn.addEventListener("click", clearSession);

clearSseBtn.addEventListener("click", () => {
  sseLog.textContent = "等待 SSE 连接...";
});

copyLogBtn.addEventListener("click", async () => {
  if (turnRecords.length === 0) return;
  const lines = turnRecords.map(
    (r) =>
      `turn=${r.turn} input=${r.input_tokens} (hit=${r.cache_hit_tokens}, miss=${r.cache_miss_tokens}) output=${r.output_tokens} cost=¥${r.cost.toFixed(6)} elapsed=${r.elapsed_ms}ms`
  );
  await navigator.clipboard.writeText(lines.join("\n"));
  const oldText = copyLogBtn.textContent;
  copyLogBtn.textContent = "已复制!";
  setTimeout(() => {
    copyLogBtn.textContent = oldText;
  }, 1500);
});

// 页面打开时自动拉一次当前 session 的 Redis 历史
loadHistory();
