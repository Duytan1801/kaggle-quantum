# Kaggle MCP OAuth refresh — root cause and fix (2026-11-30)

**Symptom.** `opencode mcp list` reports the Kaggle MCP as *connected*, but
user-scoped tools (`search_notebooks`, `list_notebook_files`,
`search_datasets`, `list_dataset_files`, `download_dataset`, …) answer
`Error: Unauthenticated` while public competition tools
(`list_competition_topics`, `get_forum_topic`, `list_competition_data_files`)
still work. The MCP server is alive; only the **authorization** is stale.

**Root cause (measured).** The credential lives in opencode's SQLite store:

```
~/.local/share/opencode/opencode.db
  table `credential`, row integration_id = 'mcp_ad3e2853ccb53959'
  value = {"type":"oauth","methodID":…,"refresh":…,"access":…,
           "expires":<epoch ms>,"metadata":{…}}
```

Kaggle's token endpoint is `https://www.kaggle.com/api/v1/oauth2/token`
(discovered via `https://www.kaggle.com/.well-known/oauth-authorization-server`).
It advertises `grant_types_supported = [authorization_code, refresh_token]`.

**The refresh works — but ONLY if `scope` is omitted:**

| request | result |
|---|---|
| `grant_type=refresh_token & refresh_token=… & client_id=opencode` | **200 OK** |
| `grant_type=refresh_token & refresh_token=… & scope=…` | **400** `{"error":"invalid_grant","error_description":"Invalid field 'scope'"}` |

opencode's MCP client sends the `scope` parameter (it is recorded in
`metadata.scope` = `"resources.admin:*"`), so its own refresh attempt is
rejected and the stored credential is **never rotated**: the row's
`time_updated` stays equal to `time_created` and the token silently expires
after its 3 h TTL (`expires_in = 10800`).

**The fix.** `harness/mcp_auth_refresh.py` performs the refresh itself (without
`scope`) and writes the new access token, refresh token and expiry straight
back into the credential row. It is idempotent and safe at any time: if the
stored token is still valid for more than `--min-remaining` seconds it does
nothing. It can also run as a daemon:

```bash
python3 harness/mcp_auth_refresh.py
python3 harness/mcp_auth_refresh.py --daemon --interval 1800
```

**Secrets.** The tokens are read from and written to opencode's private
database (mode 0600) and are **never printed, logged or committed**.

**Status.** The refresher works and was used successfully this wake
(`search_notebooks`, `search_datasets`, `list_dataset_files`,
`download_dataset` all answered). **Outstanding: wire it into
`harness/campaign_wake.sh` at wake start** so the token never expires between
wakes — the wake prompt requires a Kaggle MCP discovery call every wake, and a
stale token would silently break the mandatory sensor.

**Which CLI owns what (still true).** The **global** `kaggle` CLI owns kernels
*and* this author's datasets (it downloaded the 10.26 GB
`manwithacat/vqcc-apache-public-circuits` without error, while
`qaenv/bin/kaggle` answered `404 Not Found` on `DownloadDataset`); `qaenv/bin/kaggle`
owns our own datasets. The Kaggle MCP cannot read our own private resources
(`users.get` denied) — for our own kernels and datasets keep using the CLI that
owns them.
