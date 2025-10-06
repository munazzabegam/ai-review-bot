const ChatAssistant = (function() {
  function init(config) {
    const container = document.getElementById(config.container);
    if (!container) return;

    container.innerHTML = `
      <div style="
        width: 400px; padding: 20px; background: #fff; border-radius: 15px;
        box-shadow: 0 4px 10px rgba(0,0,0,0.1); font-family: sans-serif;">
        <h3 style="text-align:center;">🤖 AI Chat Assistant</h3>
        <div id="chat_log" style="
          height: 250px; overflow-y:auto; border:1px solid #ddd; padding:10px; border-radius:10px; margin-bottom:10px
                  ;"></div>
        <input type="text" id="chat_input" placeholder="Ask about the reviews..." 
          style="width: 75%; padding: 8px; border-radius: 10px; border: 1px solid #ccc;">
        <button id="chat_btn" style="
          width: 20%; padding: 8px; background:#4CAF50; color:white; border:none;
          border-radius:10px; cursor:pointer;">Send</button>
      </div>
    `;

    const input = document.getElementById("chat_input");
    const btn = document.getElementById("chat_btn");
    const log = document.getElementById("chat_log");

    async function sendMessage() {
      const question = input.value.trim();
      if (!question) return;
      log.innerHTML += `<p><b>You:</b> ${question}</p>`;
      input.value = "";

      try {
        const res = await fetch(config.apiUrl, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ question })
        });
        const data = await res.json();
        if (data.error) {
          log.innerHTML += `<p style="color:red;">${data.error}</p>`;
        } else {
          log.innerHTML += `<p><b>Bot:</b> ${data.answer}</p>`;
        }
        log.scrollTop = log.scrollHeight;
      } catch {
        log.innerHTML += `<p style="color:red;">Error contacting assistant.</p>`;
      }
    }

    btn.onclick = sendMessage;
    input.addEventListener("keypress", (e) => {
      if (e.key === "Enter") sendMessage();
    });
  }

  return { init };
})();

