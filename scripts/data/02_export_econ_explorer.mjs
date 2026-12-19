// Stage 2 of data DAG: export all 8 published trajectories from
// https://ai-2040.com/econ-explorer/index.html using headless Chrome CDP.
// Writes data/interim/econ_explorer_outputs.json.
//
// Run via: just export-econ (requires Node >= 22 and google-chrome/chromium).

import { spawn } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "../..");
const OUT_PATH = path.join(ROOT, "data/interim/econ_explorer_outputs.json");

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function main() {
  const chromeBin = process.env.CHROME_BIN || "google-chrome";
  const chrome = spawn(
    chromeBin,
    [
      "--headless=new",
      "--no-sandbox",
      "--disable-gpu",
      "--remote-debugging-port=19222",
      "about:blank",
    ],
    { stdio: "ignore" }
  );

  try {
    let wsUrl = null;
    for (let i = 0; i < 40; i++) {
      try {
        const res = await fetch("http://127.0.0.1:19222/json/list");
        const list = await res.json();
        const page = list.find((t) => t.type === "page");
        if (page) {
          wsUrl = page.webSocketDebuggerUrl;
          break;
        }
      } catch {}
      await sleep(250);
    }
    if (!wsUrl) throw new Error("Chrome DevTools Protocol endpoint did not start");

    const ws = new WebSocket(wsUrl);
    await new Promise((res, rej) => {
      ws.onopen = res;
      ws.onerror = rej;
    });

    let msgId = 0;
    const pending = new Map();
    ws.onmessage = (ev) => {
      const m = JSON.parse(ev.data);
      if (m.id && pending.has(m.id)) {
        const { res, rej } = pending.get(m.id);
        pending.delete(m.id);
        if (m.error) rej(new Error(m.error.message));
        else res(m.result);
      }
    };
    const send = (method, params = {}) =>
      new Promise((res, rej) => {
        const id = ++msgId;
        pending.set(id, { res, rej });
        ws.send(JSON.stringify({ id, method, params }));
      });
    const evalJS = async (expression) => {
      const r = await send("Runtime.evaluate", {
        expression,
        awaitPromise: true,
        returnByValue: true,
      });
      if (r.exceptionDetails) throw new Error(JSON.stringify(r.exceptionDetails));
      return r.result.value;
    };

    await send("Page.enable");
    await send("Page.navigate", { url: "https://ai-2040.com/econ-explorer/index.html" });

    for (let i = 0; i < 60; i++) {
      const ready = await evalJS(
        "Boolean(window._lastRunState && window._lastRunState.results && window._lastRunState.results.length > 0)"
      );
      if (ready) break;
      await sleep(500);
    }

    const combos = [
      { preset: "scenario", label: "plan_a", region: "us" },
      { preset: "scenario", label: "plan_a", region: "china" },
      { preset: "scenario", label: "plan_a", region: "row" },
      { preset: "scenario", label: "plan_a", region: "world" },
      { preset: "default", label: "default_world", region: "us" },
      { preset: "default", label: "default_world", region: "china" },
      { preset: "default", label: "default_world", region: "row" },
      { preset: "default", label: "default_world", region: "world" },
    ];

    const out = {};
    for (const c of combos) {
      const data = await evalJS(`(async () => {
        const btn = document.getElementById(${JSON.stringify(
          c.preset === "scenario" ? "presetScenario" : "presetDefault"
        )});
        btn.click();
        await new Promise(r => setTimeout(r, 350));
        const regionMap = { us: "regionUS", china: "regionChina", row: "regionRoW", world: "regionWorld" };
        const radio = document.getElementById(regionMap[${JSON.stringify(c.region)}]);
        radio.checked = true;
        radio.dispatchEvent(new Event("change"));
        await new Promise(r => setTimeout(r, 450));
        const st = window._lastRunState;
        return {
          meta: { preset: ${JSON.stringify(c.preset)}, region: ${JSON.stringify(c.region)} },
          rows: (st.results || []).map((r, i) => {
            const cr = (st.costResults || [])[i] || {};
            const dist = (st.distribution || [])[i] || {};
            return {
              year: r.year,
              Y: r.Y_predicted || r.Y,
              WorkingAgePop: r.WorkingAgePop,
              L_endogenous: r.L_endogenous,
              participation_rate: r.participation_rate,
              wc: r.wc,
              wp: r.wp,
              wage_per_worker: r.wage_per_worker,
              ubi_per_person: r.ubi_per_person || 0,
              cap_trade_tax: r._cap_trade_tax || 0,
              foreign_aid_in_us: r._foreign_aid_in_us || 0,
              foreign_aid_in_china: r._foreign_aid_in_china || 0,
              capital_share: r.capital_share,
              human_cog_share: r.human_cog_share,
              human_phys_share: r.human_phys_share,
              ai_share: r.ai_share,
              robot_share: r.robot_share,
              singularity_cutoff: Boolean(r._singularity_cutoff),
              permit_rev_to_gdp: cr.surplusTax ? cr.surplusTax.permit_revenue_to_gdp : null,
              gini_income: dist.gini_income ?? null,
              gini_wealth: dist.gini_wealth ?? null,
            };
          })
        };
      })()`);
      out[`${c.label}_${c.region}`] = data;
      console.log(`Captured ${c.label}_${c.region}: ${data.rows.length} rows`);
    }

    fs.mkdirSync(path.dirname(OUT_PATH), { recursive: true });
    fs.writeFileSync(OUT_PATH, JSON.stringify(out, null, 2) + "\n");
    console.log(`Wrote ${path.relative(ROOT, OUT_PATH)}`);
    ws.close();
  } finally {
    chrome.kill("SIGKILL");
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
