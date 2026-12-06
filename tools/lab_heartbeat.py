#!/usr/bin/env python3
"""lab_heartbeat.py — the lab's independent status heartbeat.

Writes work/evo/runs/supervisor.json with each build worker's systemd state,
so the wake (and any human) can see the lab is alive even when the LLM model
chain is down. Called by qcc-lab.service, which is driven by qcc-lab.timer
independently of campaign-wake.service.
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import subprocess

ROOT = pathlib.Path("/home/bandoc/Downloads/opencode")
OUT = ROOT / "work/evo/runs/supervisor.json"


def leg_state(leg: str) -> dict:
    try:
        r = subprocess.run(["systemctl", "--user", "is-active", f"qcc-evo@{leg}"],
                           capture_output=True, text=True, timeout=10)
        return {"active": r.stdout.strip() == "active", "state": r.stdout.strip()}
    except Exception as e:                                    # noqa: BLE001
        return {"active": False, "state": repr(e)[:80]}


def main() -> int:
    out = {"updated_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
           "legs": {leg: leg_state(leg) for leg in ("invsqrt", "chemistry", "dqi")}}
    for mark in OUT.parent.glob("*.done"):
        out[mark.stem] = "done"
    OUT.write_text(json.dumps(out, indent=1))
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())