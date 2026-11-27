import { spawn } from "node:child_process";
import { once } from "node:events";
import { readFile, writeFile } from "node:fs/promises";
import { createServer } from "node:http";

const allowed = new Set(["bench.html", "bench.mjs", "proof-only.js", "endgame.js", "rules.js"]);
const server = createServer(async (request, response) => {
  const file = request.url.slice(1);
  if (!allowed.has(file)) {
    response.writeHead(404).end();
    return;
  }
  const content = await readFile(new URL(file, import.meta.url));
  response.writeHead(200, {
    "Content-Type": file.endsWith(".html") ? "text/html; charset=utf-8" : "text/javascript; charset=utf-8",
    "Cache-Control": "no-store",
  }).end(content);
});
server.listen(0, "127.0.0.1");
try {
  await once(server, "listening");
  const [executable, profile] = process.argv.slice(2);
  const url = "http://127.0.0.1:" + server.address().port + "/bench.html";
  const browser = spawn(executable, [
    "--headless=new", "--no-first-run", "--no-default-browser-check", "--disable-extensions",
    "--user-data-dir=" + profile, "--dump-dom", url,
  ], { stdio: ["ignore", "pipe", "ignore"], windowsHide: true });
  let output = "";
  browser.stdout.setEncoding("utf8");
  browser.stdout.on("data", chunk => { output += chunk; });
  const timeout = setTimeout(() => browser.kill(), 25000);
  try {
    const [code] = await once(browser, "close");
    const match = output.match(/<pre id="result">([^<]+)<\/pre>/);
    if (code !== 0 || !match) throw new Error("Edge did not produce benchmark results");
    const report = JSON.parse(match[1]);
    const json = JSON.stringify(report, null, 2) + "\n";
    await writeFile(new URL("./edge-bench-result.json", import.meta.url), json);
    process.stdout.write(json);
  } finally {
    clearTimeout(timeout);
  }
} finally {
  server.close();
}
