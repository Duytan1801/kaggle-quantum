#!/usr/bin/env python3
"""lab_heartbeat.py -- honest liveness for the build lab.

WHY REWRITTEN (2026-12-08, the "you are idle" bug)
--------------------------------------------------
The old heartbeat asked `systemctl --user is-active qcc-evo@<leg>`.  Those units
are oneshots: they go **inactive the instant a worker finishes**, so the
heartbeat wrote `active:false` for all three legs while `evo_worker.py` was
actually running under `qcc-lab.service`.  A sensor that reports "dead" during
every gap between oneshot runs looks exactly like an idle lab and misleads the
wake into thinking nothing is happening.

Liveness is now measured from REAL work artifacts:
  * the newest `evaluations` row for a candidate of that leg (SQLite),
  * the newest worker log mtime for that leg,
  * the current PROPOSED queue depth,
and a leg is `active` if it recorded work in the last ACTIVE_WINDOW seconds.
The systemd state is kept as a separate diagnostic field, never as the verdict.
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import sqlite3
import subprocess
import time

ROOT = pathlib.Path("/home/bandoc/Downloads/opencode")
OUT = ROOT / "work/evo/runs/supervisor.json"
DB = ROOT / "work/evo/evo.sqlite3"
RUNS = ROOT / "work/evo/runs"
ACTIVE_WINDOW = 15 * 60          # a oneshot worker can run ~22 min between logs


def systemd_state(leg: str) -> str:
    try:
        r = subprocess.run(["systemctl", "--user", "is-active", f"qcc-evo@{leg}"],
                           capture_output=True, text=True, timeout=10)
        return r.stdout.strip()
    except Exception as e:                                   # noqa: BLE001
        return repr(e)[:80]


def leg_state(con: sqlite3.Connection, leg: str) -> dict:
    last_eval = None
    try:
        row = con.execute(
            "SELECT MAX(e.ts) FROM evaluations e JOIN candidates c "
            "ON c.id=e.candidate_id WHERE c.leg=?", (leg,)).fetchone()
        last_eval = row[0] if row else None
    except sqlite3.Error:
        pass
    logs = sorted(RUNS.glob(f"worker_*"), key=lambda p: p.stat().st_mtime,
                  reverse=True)
    last_log = logs[0].stat().st_mtime if logs else 0
    legend = RUNS / f"{leg}.log"
    if legend.exists():
        last_log = max(last_log, legend.stat().st_mtime)
    age = time.time() - last_log if last_log else 1e9
    # evo_engine.now() writes LOCAL naive 'YYYY-MM-DD HH:MM:SS' into the DB
    # (measured 2026-12-08: DB 14:04 vs UTC 07:04).  Parsing it as UTC made
    # eval_age negative and every leg look permanently fresh.  Compare in
    # local naive time instead.
    eval_age = 1e9
    if last_eval:
        try:
            t = dt.datetime.strptime(last_eval, "%Y-%m-%d %H:%M:%S")
            eval_age = (dt.datetime.now() - t).total_seconds()
        except ValueError:
            pass
    fresh = min(age, eval_age) < ACTIVE_WINDOW
    depth = 0
    try:
        depth = con.execute(
            "SELECT count(*) FROM candidates WHERE leg=? AND status='PROPOSED'",
            (leg,)).fetchone()[0]
    except sqlite3.Error:
        pass
    return {
        "active": fresh,
        "state": "working" if fresh else "idle-but-armed",
        "systemd": systemd_state(leg),
        "last_eval_local": last_eval,
        "last_log_age_s": int(age) if age < 1e8 else None,
        "proposed": depth,
    }


def main() -> int:
    try:
        con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True, timeout=10)
    except sqlite3.Error:
        con = sqlite3.connect(str(DB), timeout=10)
    out = {
        "updated_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "note": "active = real work in the last 15 min (evaluations/worker logs), "
                "not the systemd oneshot state",
        "legs": {leg: leg_state(con, leg) for leg in
                 ("invsqrt", "chemistry", "dqi")},
    }
    con.close()
    for mark in OUT.parent.glob("*.done"):
        out[mark.stem] = "done"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
