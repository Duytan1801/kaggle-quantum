#!/usr/bin/env python3
"""mcp_auth_refresh.py — keep the Kaggle MCP OAuth credential alive.

WHY THIS EXISTS
---------------
`opencode mcp list` reports the Kaggle MCP as "connected" even when its OAuth
access token has expired, because the transport is fine and only the
*authorization* is stale.  The visible symptom is that user-scoped Kaggle MCP
tools (`search_notebooks`, `list_notebook_files`, ...) answer

    Error: Unauthenticated

while public competition tools (`list_competition_topics`, `get_forum_topic`,
`list_competition_data_files`) still work.

ROOT CAUSE (measured 2026-11-30)
--------------------------------
The credential lives in opencode's SQLite store:

    ~/.local/share/opencode/opencode.db
      table `credential`, row integration_id = 'mcp_ad3e2853ccb53959'
      value = {"type":"oauth","methodID":...,"refresh":...,"access":...,
               "expires":<epoch ms>,"metadata":{...}}

Kaggle's token endpoint is `https://www.kaggle.com/api/v1/oauth2/token`
(discovered via https://www.kaggle.com/.well-known/oauth-authorization-server).
It advertises `grant_types_supported = [authorization_code, refresh_token]`.

The refresh works — but ONLY if `scope` is omitted:

    grant_type=refresh_token & refresh_token=... & client_id=opencode   -> 200 OK
    grant_type=refresh_token & refresh_token=... & scope=...           -> 400
        {"error":"invalid_grant","error_description":"Invalid field 'scope'"}

opencode's MCP client sends the `scope` parameter (it is recorded in
`metadata.scope` = "resources.admin:*"), so its own refresh attempt is
rejected and the stored credential is never rotated: the row's
`time_updated` stays equal to `time_created` and the token silently expires
after its 3 h TTL (`expires_in = 10800`).

THE FIX
-------
This script performs the refresh itself (without `scope`) and writes the new
access token, refresh token and expiry straight back into the credential row.
It is idempotent and safe to run at any time: if the stored token is still
valid for more than `--min-remaining` seconds it does nothing.

It is wired into `harness/campaign_wake.sh` (every wake) and can also be run
as a daemon:

    python3 harness/mcp_auth_refresh.py            # refresh if needed
    python3 harness/mcp_auth_refresh.py --daemon --interval 1800

SECRETS: the tokens are read from and written to opencode's private database
(mode 0600) and are never printed, logged, or committed.
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import sqlite3
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

DB = pathlib.Path(os.path.expanduser("~/.local/share/opencode/opencode.db"))
TOKEN_EP = "https://www.kaggle.com/api/v1/oauth2/token"
KAGGLE_INTEGRATION = "mcp_ad3e2853ccb53959"
CLIENT_ID = "opencode"


def _read_credential(con: sqlite3.Connection):
    row = con.execute(
        "SELECT value FROM credential WHERE integration_id = ?",
        (KAGGLE_INTEGRATION,),
    ).fetchone()
    if row is None:
        return None
    return json.loads(row[0])


def _write_credential(con: sqlite3.Connection, value: dict) -> None:
    con.execute(
        "UPDATE credential SET value = ?, time_updated = ? WHERE integration_id = ?",
        (json.dumps(value), int(time.time() * 1000), KAGGLE_INTEGRATION),
    )
    con.commit()


def refresh_token(cred: dict) -> dict:
    """Exchange the refresh token for a new access token.  NO `scope` field."""
    fields = {
        "grant_type": "refresh_token",
        "refresh_token": cred["refresh"],
        "client_id": CLIENT_ID,
    }
    body = urllib.parse.urlencode(fields).encode()
    req = urllib.request.Request(
        TOKEN_EP,
        data=body,
        method="POST",
        headers={
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        payload = json.load(resp)

    access = payload.get("access_token") or payload.get("accessToken")
    refresh = payload.get("refresh_token") or payload.get("refreshToken")
    expires_in = int(payload.get("expires_in") or payload.get("expiresIn") or 10800)
    if not access or not refresh:
        raise RuntimeError(f"unexpected token response keys: {sorted(payload)}")
    return {"access": access, "refresh": refresh, "expires_in": expires_in}


def refresh_once(min_remaining: int = 900, force: bool = False) -> str:
    """Refresh the stored credential if it is stale.  Returns a status string."""
    if not DB.is_file():
        return f"skip: no opencode db at {DB}"
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    try:
        cred = _read_credential(con)
    finally:
        con.close()
    if cred is None:
        return "skip: no kaggle MCP credential row"

    now = int(time.time() * 1000)
    remaining = cred.get("expires", 0) - now
    if not force and remaining > min_remaining * 1000:
        return f"ok: token still valid for {remaining / 1000:.0f}s"

    new = refresh_token(cred)
    cred["access"] = new["access"]
    cred["refresh"] = new["refresh"]
    cred["expires"] = now + new["expires_in"] * 1000

    con = sqlite3.connect(str(DB), timeout=30)
    try:
        _write_credential(con, cred)
    finally:
        con.close()
    return (
        f"refreshed: new access token valid for {new['expires_in']}s "
        f"(old token had {remaining / 1000:.0f}s left)"
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--daemon", action="store_true", help="loop forever")
    ap.add_argument("--interval", type=int, default=1800, help="daemon sleep (s)")
    ap.add_argument("--min-remaining", type=int, default=900,
                    help="refresh when fewer than this many seconds remain")
    ap.add_argument("--force", action="store_true", help="refresh even if valid")
    a = ap.parse_args()

    if not a.daemon:
        try:
            print(refresh_once(a.min_remaining, a.force))
        except Exception as exc:  # noqa: BLE001
            print(f"refresh failed: {type(exc).__name__}: {exc}", file=sys.stderr)
            return 1
        return 0

    while True:
        try:
            print(f"[mcp-auth] {refresh_once(a.min_remaining)}", flush=True)
        except Exception as exc:  # noqa: BLE001
            print(f"[mcp-auth] refresh failed: {type(exc).__name__}: {exc}", flush=True)
        time.sleep(a.interval)


if __name__ == "__main__":
    sys.exit(main())
