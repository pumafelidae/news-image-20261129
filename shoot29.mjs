// Screenshot helper for The Global Ledger (news-image-20261129).
//
// The Hatch Chromium build in this VM refuses to start without its
// WebGL domain policy switches, and its CLI --screenshot writes nothing,
// so screenshots go through puppeteer-core over CDP instead.
// Usage: node shoot29.mjs <file-url-or-path> <out-png>
// Renders at exactly 1024x1024, device scale factor 1.

import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const require = createRequire("/home/hatch/workspace/chrome-setup/package.json");
const puppeteer = require("puppeteer-core");

const POLICY_PATH = "/home/hatch/workspace/makefun/webgl-policy.txt";
const policy = readFileSync(POLICY_PATH, "utf8");
const policySha = createHash("sha256").update(policy).digest("hex");

const target = process.argv[2];
const outPath = process.argv[3];
if (!target || !outPath) {
  console.error("usage: node shoot29.mjs <url> <out-png>");
  process.exit(2);
}
const url = target.startsWith("http") || target.startsWith("file:") || target.startsWith("data:")
  ? target
  : "file://" + target;

const profile = mkdtempSync(join(tmpdir(), "chrome29-"));
const browser = await puppeteer.launch({
  executablePath: "/opt/meta-chromium/chrome",
  headless: "new",
  userDataDir: profile,
  args: [
    "--no-sandbox",
    "--disable-gpu",
    "--disable-dev-shm-usage",
    "--use-angle=swiftshader",
    "--enable-unsafe-swiftshader",
    "--ignore-gpu-blocklist",
    "--enable-webgl",
    `--hatch-webgl-allowed-domains-file=${POLICY_PATH}`,
    `--hatch-webgl-allowed-domains-sha256=${policySha}`,
    "--hide-scrollbars",
    "--force-device-scale-factor=1",
    "--window-size=1024,1024",
  ],
  defaultViewport: { width: 1024, height: 1024 },
});
try {
  const page = await browser.newPage();
  await page.goto(url, { waitUntil: "networkidle0", timeout: 60000 });
  await page.screenshot({ path: outPath, type: "png" });
  console.log(`screenshot wrote ${outPath}`);
} finally {
  await browser.close();
}
