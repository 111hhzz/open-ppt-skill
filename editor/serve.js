#!/usr/bin/env node
/**
 * Standalone local editor server for the installed skill folder.
 *
 * The npm package (bin/open-kimi-ppt-skill.js serve) may be unavailable when
 * the package has been unpublished or the machine has no registry access.
 * This script serves the same offline neo-ppt mirror straight from the skill
 * directory so manual preview / editing never depends on the registry.
 *
 * Usage:
 *   node editor/serve.js [--port 55173] [--host 127.0.0.1] [--open]
 */

import { createReadStream, statSync } from "node:fs";
import { createServer } from "node:http";
import { dirname, extname, resolve, sep } from "node:path";
import { fileURLToPath } from "node:url";
import { spawn } from "node:child_process";

const editorRoot = resolve(dirname(fileURLToPath(import.meta.url)));

const contentTypes = new Map([
  [".css", "text/css; charset=utf-8"],
  [".html", "text/html; charset=utf-8"],
  [".ico", "image/x-icon"],
  [".js", "text/javascript; charset=utf-8"],
  [".json", "application/json; charset=utf-8"],
  [".jpeg", "image/jpeg"],
  [".jpg", "image/jpeg"],
  [".mjs", "text/javascript; charset=utf-8"],
  [".png", "image/png"],
  [".svg", "image/svg+xml"],
  [".ttf", "font/ttf"],
  [".wasm", "application/wasm"],
  [".woff", "font/woff"],
  [".woff2", "font/woff2"],
]);

function parseArgs(argv) {
  const options = { host: "127.0.0.1", port: 55173, open: false };
  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === "--port") {
      const port = Number(argv[++i]);
      // 0 means "pick a free port", matching lib/editor-server.js.
      if (!Number.isInteger(port) || port < 0 || port > 65535) {
        throw new Error("--port must be an integer between 0 and 65535");
      }
      options.port = port;
    } else if (arg === "--host") {
      options.host = argv[++i] || options.host;
    } else if (arg === "--open") {
      options.open = true;
    } else if (arg === "-h" || arg === "--help") {
      console.log(
        "Start the local PPTD editor and exporter.\n\n" +
          "Usage:\n  node editor/serve.js [options]\n\n" +
          "Options:\n  --port <number>  HTTP port (default: 55173)\n" +
          "  --host <host>    Bind address (default: 127.0.0.1)\n" +
          "  --open           Open the editor in the default browser\n",
      );
      process.exit(0);
    } else {
      throw new Error(`unknown argument: ${arg}`);
    }
  }
  return options;
}

function respond(response, statusCode, message) {
  response.writeHead(statusCode, {
    "Content-Type": "text/plain; charset=utf-8",
    "Cache-Control": "no-store",
    "X-Content-Type-Options": "nosniff",
  });
  response.end(message);
}

const server = createServer((request, response) => {
  if (request.method !== "GET" && request.method !== "HEAD") {
    respond(response, 405, "Method Not Allowed");
    return;
  }

  let pathname;
  try {
    pathname = decodeURIComponent(new URL(request.url ?? "/", "http://localhost").pathname);
  } catch {
    respond(response, 400, "Bad Request");
    return;
  }

  if (pathname.endsWith("/")) pathname += "index.html";
  const filePath = resolve(editorRoot, `.${pathname}`);
  if (filePath !== editorRoot && !filePath.startsWith(editorRoot + sep)) {
    respond(response, 403, "Forbidden");
    return;
  }

  let stats;
  try {
    stats = statSync(filePath);
  } catch {
    respond(response, 404, "Not Found");
    return;
  }
  if (!stats.isFile()) {
    respond(response, 404, "Not Found");
    return;
  }

  response.writeHead(200, {
    "Content-Type": contentTypes.get(extname(filePath).toLowerCase()) ?? "application/octet-stream",
    "Content-Length": stats.size,
    "Cache-Control": "no-store",
    "X-Content-Type-Options": "nosniff",
  });
  if (request.method === "HEAD") {
    response.end();
    return;
  }
  const stream = createReadStream(filePath);
  stream.on("error", () => response.destroy());
  stream.pipe(response);
});

function openBrowser(url) {
  const command =
    process.platform === "darwin" ? "open" : process.platform === "win32" ? "cmd" : "xdg-open";
  const args = process.platform === "win32" ? ["/c", "start", "", url] : [url];
  const child = spawn(command, args, { detached: true, stdio: "ignore" });
  child.on("error", (error) => console.warn(`Could not open the browser: ${error.message}`));
  child.unref();
}

try {
  const options = parseArgs(process.argv.slice(2));
  server.listen(options.port, options.host, () => {
    const address = server.address();
    const port = typeof address === "object" && address ? address.port : options.port;
    const url = `http://${options.host}:${port}/`;
    console.log(`Open Kimi PPT editor is running at ${url}`);
    console.log("Press Ctrl+C to stop the server.");
    if (options.open) openBrowser(url);
  });
} catch (error) {
  console.error(`Error: ${error.message}`);
  process.exitCode = 1;
}
