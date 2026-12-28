#!/usr/bin/env node
/**
 * Headless smoke: long emoji assistant bubbles keep all graphemes in the DOM.
 * Uses Chrome CDP (same approach as local harness browser checks).
 */
import { spawn } from "node:child_process";
import { fileURLToPath } from "node:url";
import path from "node:path";
import fs from "node:fs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const INDEX = path.join(ROOT, "index.html");

function sleep(ms) {
  return new Promise((r) => setTimeout(r, ms));
}

async function main() {
  if (!fs.existsSync(INDEX)) {
    console.error("FAIL: run scripts/verify_harness.sh first to build index.html");
    process.exit(1);
  }

  const port = 9400 + Math.floor(Math.random() * 400);
  const chrome = spawn(
    "google-chrome",
    [
      "--headless=new",
      "--no-sandbox",
      "--disable-gpu",
      `--remote-debugging-port=${port}`,
      `--user-data-dir=/tmp/cdp/emoji-smoke-${port}`,
      "--allow-file-access-from-files",
      "about:blank",
    ],
    { stdio: "ignore" }
  );

  let list;
  for (let i = 0; i < 60; i++) {
    try {
      list = await (await fetch(`http://127.0.0.1:${port}/json`)).json();
      break;
    } catch {
      await sleep(120);
    }
  }
  if (!list?.length) {
    console.error("FAIL: Chrome CDP did not start");
    chrome.kill();
    process.exit(1);
  }

  const ws = new WebSocket(list.find((x) => x.type === "page").webSocketDebuggerUrl);
  await new Promise((r) => (ws.onopen = r));
  let id = 0;
  const pend = {};
  ws.onmessage = (e) => {
    const m = JSON.parse(e.data);
    if (m.id && pend[m.id]) {
      pend[m.id](m.result);
      delete pend[m.id];
    }
  };
  const send = (method, params = {}) =>
    new Promise((r) => {
      pend[++id] = r;
      ws.send(JSON.stringify({ id, method, params }));
    });
  const evalExpr = async (expression) => {
    const r = await send("Runtime.evaluate", {
      expression,
      awaitPromise: true,
      returnByValue: true,
    });
    if (r.exceptionDetails) {
      throw new Error(r.exceptionDetails.exception?.description || "evaluate failed");
    }
    return r.result.value;
  };

  await send("Runtime.enable");
  await send("Page.navigate", { url: `file://${INDEX}` });
  await sleep(5000);

  const sample =
    "👍🙂📦🚀✨🎉💡🔥⭐️🌟💖🎁🎯✅❌⚠️🛠️📊📦🐛🧪📝🔧🌐💬🤖🧠";
  const script = `(async()=>{
    const sample = ${JSON.stringify(sample)};
    window.__1CHarnessBackend = true;
    const inCount = harnessCodePointCount(sample);
  const html = formatModelBubbleHtml(sample, false);
  const plainUses = html.indexOf("kb-chat-plain") >= 0;
  const d = document.createElement("div");
  d.className = "kb-msg-body kb-msg-body--md";
  d.style.width = "240px";
  d.innerHTML = html;
  document.body.appendChild(d);
  const outCount = harnessCodePointCount(d.textContent);
  const style = getComputedStyle(d.querySelector("p") || d);
  const font = style.fontFamily || "";
  return JSON.stringify({
    inCount,
    outCount,
    plainUses,
    font,
    ok: plainUses && outCount >= inCount && inCount >= 20,
  });
})()`;

  const raw = await evalExpr(script);
  const result = JSON.parse(raw);
  chrome.kill();
  ws.close();

  if (!result.ok) {
    console.error("FAIL: emoji bubble smoke", result);
    process.exit(1);
  }
  console.log("OK: emoji_render_smoke", result);
}

main().catch((e) => {
  console.error("FAIL:", e.message || e);
  process.exit(1);
});