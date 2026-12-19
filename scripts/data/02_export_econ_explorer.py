"""Stage 2: export the AI 2040 Economic Growth Explorer via headless Chrome (POSIX)."""
from __future__ import annotations

import argparse
import json
import os
import socket
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

URL = "https://ai-2040.com/econ-explorer/index.html"
OUTPUT = Path(__file__).resolve().parents[2] / "data/interim/econ_explorer_outputs.json"


@contextmanager
def chrome(no_sandbox: bool):
    with TemporaryDirectory() as profile:
        args = [
            os.environ.get("CHROME_BIN", "google-chrome"),
            "--headless=new", "--remote-debugging-pipe", f"--user-data-dir={profile}",
            "--disable-gpu", "--log-level=3", "about:blank",
        ]
        if no_sandbox:
            args.append("--no-sandbox")
        client, child = socket.socketpair()
        # Chrome reads NUL-delimited CDP messages on fd 3 and writes replies on fd 4.
        with client, child:
            pid = os.posix_spawnp(
                args[0], args, os.environ,
                file_actions=[(os.POSIX_SPAWN_DUP2, child.fileno(), 3), (os.POSIX_SPAWN_DUP2, 3, 4)],
            )
            child.close()
            client.settimeout(45)
            cdp = CDP(client)
            try:
                yield cdp
                cdp.call("Browser.close")
            finally:
                client.close()
                os.waitpid(pid, 0)


class CDP:
    def __init__(self, client: socket.socket):
        self.client = client
        self.buffer = b""
        self.seq = 0

    def receive(self) -> dict:
        while b"\0" not in self.buffer:
            data = self.client.recv(65536)
            if not data:
                raise RuntimeError("Chrome closed the debugging pipe")
            self.buffer += data
        raw, self.buffer = self.buffer.split(b"\0", 1)
        return json.loads(raw)

    def call(self, method: str, session: str | None = None, **params) -> dict:
        self.seq += 1
        request = {"id": self.seq, "method": method, "params": params}
        if session:
            request["sessionId"] = session
        self.client.sendall(json.dumps(request).encode() + b"\0")
        while True:
            reply = self.receive()
            if reply.get("id") == self.seq:
                if "error" in reply:
                    raise RuntimeError(f"{method}: {reply['error']}")
                return reply["result"]


# Preserve the Explorer settling times: the first state alone can give different world totals.
CAPTURE = """async (preset, region) => {
    const wait = ms => new Promise(resolve => setTimeout(resolve, ms));
    async function waitFor(test) {
        const deadline = Date.now() + 10000;
        while (!test()) {
            if (Date.now() > deadline) throw Error(`Explorer timed out: ${preset}/${region}`);
            await wait(50);
        }
    }
    await waitFor(() => window._lastRunState?.results?.length);
    const previous = window._lastRunState;
    document.getElementById(preset === 'scenario' ? 'presetScenario' : 'presetDefault').click();
    await wait(350);
    await waitFor(() => window._lastRunState !== previous);
    const presetState = window._lastRunState;
    const radio = document.querySelector(`input[name="regionMode"][value="${region}"]`);
    radio.checked = true;
    radio.dispatchEvent(new Event('change'));
    await wait(450);
    await waitFor(() => window._lastRunState !== presetState && window._lastRunState.region === region);
    const s = window._lastRunState;
    return s.results.map((r, i) => ({
        year: r.year, Y: r.Y_predicted ?? r.Y, WorkingAgePop: r.WorkingAgePop,
        L_endogenous: r.L_endogenous, participation_rate: r.participation_rate,
        wbar: r.wbar, wc: r.wc, wp: r.wp, wage_per_worker: r.wage_per_worker,
        ubi_per_person: r.ubi_per_person ?? 0, cap_trade_tax: r._cap_trade_tax ?? 0,
        foreign_aid_in_us: r._foreign_aid_in_us ?? 0, foreign_aid_in_china: r._foreign_aid_in_china ?? 0,
        capital_share: r.capital_share, human_cog_share: r.human_cog_share, human_phys_share: r.human_phys_share,
        ai_share: r.ai_share, robot_share: r.robot_share, singularity_cutoff: Boolean(r._singularity_cutoff),
        permit_rev_to_gdp: s.costResults?.[i]?.surplusTax?.permit_revenue_to_gdp ?? null,
        gini_income: s.distribution?.[i]?.gini_income ?? null, gini_wealth: s.distribution?.[i]?.gini_wealth ?? null
    }));
}"""


def export(cdp: CDP) -> dict:
    target = cdp.call("Target.createTarget", url="about:blank")["targetId"]
    session = cdp.call("Target.attachToTarget", targetId=target, flatten=True)["sessionId"]
    cdp.call("Page.enable", session)
    nav = cdp.call("Page.navigate", session, url=URL)
    if "errorText" in nav:
        raise RuntimeError(nav["errorText"])
    while cdp.receive().get("method") != "Page.domContentEventFired":
        pass

    out = {}
    for preset, label in [("scenario", "plan_a"), ("default", "default_world")]:
        for region in ("us", "china", "row", "world"):
            key = f"{label}_{region}"
            result = cdp.call(
                "Runtime.evaluate", session, awaitPromise=True, returnByValue=True,
                expression=f"({CAPTURE})('{preset}', '{region}')",
            )
            if "exceptionDetails" in result:
                raise RuntimeError(f"{key}: {result['exceptionDetails']}")
            rows = result["result"]["value"]
            if not rows:
                raise ValueError(f"Empty series: {key}")
            out[key] = {"meta": {"preset": preset, "region": region}, "rows": rows}
            print(f"Captured {key}: {len(rows)} rows")
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument(
        "--no-sandbox", action="store_true", help="Only for isolated containers without Chrome sandbox support"
    )
    args = parser.parse_args()
    with chrome(args.no_sandbox) as cdp:
        out = export(cdp)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
