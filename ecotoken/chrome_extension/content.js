// ================= CONFIG =================
const BACKEND_URL = "http://127.0.0.1:5000/optimize";
const SUPPORTED_SITES = [
  "chat.openai.com",
  "gemini.google.com",
  "perplexity.ai",
  "deepseek.com",
  "cursor.sh"
];

// ================= CREATE BUTTON =================
function createOptimizeButton() {
  if (document.getElementById("optimize-btn-eco")) return;

  const btn = document.createElement("button");
  btn.id = "optimize-btn-eco";
  btn.innerHTML = "⚡ Optimize Prompt";
  btn.style.cssText = `
    position: fixed;
    bottom: 25px;
    right: 25px;
    background: linear-gradient(135deg, #00b09b, #96c93d);
    color: white;
    border: none;
    border-radius: 30px;
    padding: 14px 22px;
    font-size: 15px;
    font-weight: 600;
    box-shadow: 0 4px 20px rgba(0,0,0,0.25);
    cursor: pointer;
    transition: all 0.3s ease;
    z-index: 999999;
  `;
  btn.onmouseenter = () => (btn.style.transform = "scale(1.08)");
  btn.onmouseleave = () => (btn.style.transform = "scale(1)");
  btn.onclick = optimizePrompt;

  document.body.appendChild(btn);
}

// ================= FIND PROMPT BOX =================
function getPromptBox() {
  const chatGPT = document.querySelector("div[contenteditable='true'][data-id]") || document.querySelector("div[contenteditable='true']");
  const gemini = document.querySelector("textarea[aria-label*='Enter a prompt']") || document.querySelector("textarea");
  const perplexity = document.querySelector("textarea[placeholder*='Ask anything']") || document.querySelector("textarea");
  const deepseek = document.querySelector("textarea") || document.querySelector("div[contenteditable='true']");
  return chatGPT || gemini || perplexity || deepseek;
}

// ================= OPTIMIZE FUNCTION =================
async function optimizePrompt() {
  const btn = document.getElementById("optimize-btn-eco");
  const promptBox = getPromptBox();

  if (!promptBox) {
    alert("⚠️ Could not find a prompt input box.");
    return;
  }

  const originalPrompt = promptBox.value !== undefined ? promptBox.value : promptBox.innerText || promptBox.textContent;
  if (!originalPrompt.trim()) {
    alert("Please enter a prompt first!");
    return;
  }

  btn.disabled = true;
  btn.innerText = "⏳ Optimizing...";

  try {
    const response = await fetch(BACKEND_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: originalPrompt })
    });

    if (!response.ok) throw new Error("Server error");
    const data = await response.json();

    const optimized = data.compressed_prompt || originalPrompt;

    // Replace prompt in box
    if (promptBox.value !== undefined) {
      promptBox.value = optimized;
    } else {
      promptBox.innerText = optimized;
      promptBox.textContent = optimized;
    }

    promptBox.dispatchEvent(new Event("input", { bubbles: true }));

    btn.innerText = "✅ Optimized!";
    setTimeout(() => {
      btn.innerText = "⚡ Optimize Prompt";
      btn.disabled = false;
    }, 2000);

  } catch (err) {
    console.error("Optimization failed:", err);
    alert("⚠️ Optimization failed. Make sure Flask server is running.");
    btn.innerText = "⚡ Optimize Prompt";
    btn.disabled = false;
  }
}

// ================= INITIALIZE =================
function initButton() {
  if (!SUPPORTED_SITES.some(site => window.location.hostname.includes(site))) return;

  const observer = new MutationObserver(() => {
    if (!document.getElementById("optimize-btn-eco")) {
      createOptimizeButton();
    }
  });

  observer.observe(document.body, { childList: true, subtree: true });
}

window.addEventListener("load", initButton);
