import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import test from "node:test";
import { fileURLToPath } from "node:url";
import path from "node:path";

const here = path.dirname(fileURLToPath(import.meta.url));
const serveScript = path.join(here, "..", "editor", "serve.js");

function startServer() {
  const child = spawn(process.execPath, [serveScript, "--port", "0"], {
    stdio: ["ignore", "pipe", "pipe"],
  });
  return new Promise((resolve, reject) => {
    let buffer = "";
    const timer = setTimeout(() => {
      child.kill();
      reject(new Error("server did not report its URL in time"));
    }, 15000);
    child.stdout.setEncoding("utf8");
    child.stdout.on("data", (chunk) => {
      buffer += chunk;
      const match = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(buffer);
      if (!match) return;
      clearTimeout(timer);
      resolve({ child, url: `http://127.0.0.1:${match[1]}` });
    });
    child.on("error", (error) => {
      clearTimeout(timer);
      reject(error);
    });
  });
}

test("editor/serve.js starts a standalone server that serves the editor", async () => {
  const { child, url } = await startServer();
  try {
    const index = await fetch(`${url}/`);
    assert.equal(index.status, 200);
    assert.match(index.headers.get("content-type"), /^text\/html/);

    const html = await index.text();
    assert.match(html, /打开 PPTD 文件夹/);

    const bridge = await fetch(`${url}/local-bridge.js`);
    assert.equal(bridge.status, 200);

    const wasm = await fetch(`${url}/neo-ppt/assets/pptd_wasm_bg-DPPWdROu.wasm`);
    assert.equal(wasm.status, 200);
  } finally {
    child.kill();
  }
});

test("editor/serve.js refuses to serve files outside the editor directory", async () => {
  const { child, url } = await startServer();
  try {
    const response = await fetch(`${url}/../../etc/passwd`);
    assert.ok(response.status === 403 || response.status === 404);
  } finally {
    child.kill();
  }
});
