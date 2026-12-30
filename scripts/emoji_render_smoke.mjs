#!/usr/bin/env node
/**
 * Repro + regression: Windows WebKit emoji list (session s-1798465985406) must use
 * plain bubble (not marked <ol>) and preserve all emoji graphemes in the DOM.
 */
import { spawn } from "node:child_process";
import { fileURLToPath } from "node:url";
import path from "node:path";
import fs from "node:fs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const INDEX = path.join(ROOT, "index.html");
const FIXTURE = path.join(ROOT, "scripts", "fixtures", "s-1798465985406.json");
const STORE_COPIES = [
  path.resolve("/cursor/stores/self/uploads/s-1798465985406 (2).json"),
  path.resolve("/cursor/stores/self/uploads/s-1798465985406.json"),
];

const EMOJI_RUN =
  "👍🙂📦🚀✨🎉💡🔥⭐️🌟💖🎁🎯✅❌⚠️🛠️📊📦🐛🧪📝🔧🌐💬🤖🧠";
const BUNDLED_FACE = "Harness Bundled Emoji";

function loadSessionMessages() {
  const sources = [FIXTURE, ...STORE_COPIES];
  for (const p of sources) {
    if (!fs.existsSync(p)) continue;
    const data = JSON.parse(fs.readFileSync(p, "utf8"));
    const byId = (id) =>
      (data.messages || []).find((m) => m.id === id && typeof m.content === "string");
    const msg1 = byId("msg-1");
    const msg3 = byId("msg-3");
    if (msg1 && msg3) {
      return { msg1: msg1.content, msg3: msg3.content, source: p };
    }
    if (msg1) {
      return { msg1: msg1.content, msg3: null, source: p };
    }
  }
  throw new Error(
    `missing session fixture (expected ${FIXTURE} or store copy with msg-1)`
  );
}

function sleep(ms) {
  return new Promise((r) => setTimeout(r, ms));
}

async function main() {
  const { msg1: listMsg, msg3: listMsg3, source } = loadSessionMessages();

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

  const script = `(async()=>{
    window.__1CHarnessBackend = true;
    function countPictographic(text) {
      var n = 0;
      try {
        if (typeof Intl !== "undefined" && Intl.Segmenter) {
          var seg = new Intl.Segmenter(void 0, { granularity: "grapheme" });
          for (var part of seg.segment(String(text))) {
            if (/\\p{Extended_Pictographic}/u.test(part.segment)) n++;
          }
          return n;
        }
      } catch (e) {}
      var units = harnessSplitGraphemeUnits(text);
      for (var i = 0; i < units.length; i++) {
        if (harnessIsEmojiGrapheme(units[i])) n++;
      }
      return n;
    }
    const bundledFace = ${JSON.stringify(BUNDLED_FACE)};
    const listMsg = ${JSON.stringify(listMsg)};
    const listMsg3 = ${JSON.stringify(listMsg3)};
    const runMsg = ${JSON.stringify(EMOJI_RUN)};
    function check(label, sample, minPictographic, requirePlain) {
      const expectPlain = harnessShouldUsePlainBubble(sample);
      const html = formatModelBubbleHtml(sample, false);
      const plainUses = html.indexOf("kb-chat-plain") >= 0;
      const markedList = html.indexOf("<ol") >= 0;
      const d = document.createElement("div");
      d.className = "kb-msg-body kb-msg-body--md";
      if (expectPlain) d.classList.add("kb-msg-body--emoji");
      d.style.width = "280px";
      d.innerHTML = html;
      document.body.appendChild(d);
      const sourcePict = countPictographic(sample);
      const domPict = countPictographic(d.textContent);
      const plainEl = d.querySelector(".kb-chat-plain");
      const plainEmojiMod = html.indexOf("kb-chat-plain--emoji") >= 0;
      const plainFont = plainEl ? getComputedStyle(plainEl).fontFamily : "";
      const glyphFont = d.querySelector(".kb-emoji-glyph")
        ? getComputedStyle(d.querySelector(".kb-emoji-glyph")).fontFamily
        : "";
      const ok =
        expectPlain === requirePlain &&
        plainUses === requirePlain &&
        plainEmojiMod === requirePlain &&
        !markedList &&
        domPict >= minPictographic &&
        sourcePict >= minPictographic &&
        plainFont.indexOf(bundledFace) >= 0 &&
        glyphFont.indexOf(bundledFace) >= 0;
      return {
        label,
        expectPlain,
        plainUses,
        plainEmojiMod,
        markedList,
        sourcePict,
        domPict,
        plainFont,
        glyphFont,
        ok,
      };
    }
    const out = [
      check("session_msg1_s1798465985406", listMsg, 20, true),
      check("emoji_run", runMsg, 20, true),
    ];
    if (listMsg3) {
      out.push(check("session_msg3_s1798465985406", listMsg3, 20, true));
    }
    return JSON.stringify(out);
  })()`;

  const raw = await evalExpr(script);
  const results = JSON.parse(raw);
  chrome.kill();
  ws.close();

  const failed = results.filter((r) => !r.ok);
  if (failed.length) {
    console.error("FAIL: emoji_render_smoke", { source, failed, results });
    process.exit(1);
  }
  console.log("OK: emoji_render_smoke", { source, results });
}

main().catch((e) => {
  console.error("FAIL:", e.message || e);
  process.exit(1);
});