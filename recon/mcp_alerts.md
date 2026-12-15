# MCP alerts — arXiv topic watches (2026-12-15 10:26 UTC)

Produced mechanically by `harness/mcp_pulse.py` (same code path as the `arxiv` MCP `check_alerts` tool). Topics are registered with `arxiv.watch_topic`; add more with the MCP tool, not by editing `watched_topics.json`.

watch_seed: registered/updated 5 breakthrough watches
- ("in-place" OR "ancilla-free" OR "dirty ancilla") AND (decoder OR decoding OR syndrome) AND ("GF(2" OR "finite… -> {
  "status": "success",
  "message": "Topic watch saved",
  "topic": {
    "topic": "(\"in-place\" 
- ("early measurement" OR "mid-circuit measurement" OR "qubit reuse" OR "measurement-based uncompute") AND (Toff… -> {
  "status": "success",
  "message": "Topic watch saved",
  "topic": {
    "topic": "(\"early measu
- ("finite field" OR "GF(2^m)") AND (multiplication OR inversion OR squaring) AND (quantum OR reversible) AND (T… -> {
  "status": "success",
  "message": "Topic watch saved",
  "topic": {
    "topic": "(\"finite fiel
- (superoptimization OR "e-graph" OR "program synthesis" OR "automatic differentiation") AND ("reversible circui… -> {
  "status": "success",
  "message": "Topic watch saved",
  "topic": {
    "topic": "(superoptimiza
- ("Berlekamp-Massey" OR "Reed-Solomon" OR BCH OR "error locator") AND (quantum OR reversible) AND (gate OR Toff… -> {
  "status": "success",
  "message": "Topic watch saved",
  "topic": {
    "topic": "(\"Berlekamp-M
(before: {   "status": "success",   "watch_count": 5,   "watches": [     {       "topic": "(\"in-place\" OR \"ancilla-free\" OR \"dirty ancilla\") AND (decoder OR decodi | after: {   "status": "success",   "watch_count": 5,   "watches": [     {       "topic": "(\"in-place\" OR \"ancilla-free\" OR \"dirty ancilla\") AND (decoder OR decodi)

{
  "status": "success",
  "checked_topics": 5,
  "alerts": [
    {
      "topic": "(\"in-place\" OR \"ancilla-free\" OR \"dirty ancilla\") AND (decoder OR decoding OR syndrome) AND (\"GF(2\" OR \"finite field\" OR quantum)",
      "last_checked": "2026-12-15T09:50:21.555049+00:00",
      "new_paper_count": 0,
      "new_papers": [],
      "has_more": false
    },
    {
      "topic": "(\"early measurement\" OR \"mid-circuit measurement\" OR \"qubit reuse\" OR \"measurement-based uncompute\") AND (Toffoli OR \"gate count\") AND quantum",
      "last_checked": "2026-12-15T09:50:21.555049+00:00",
      "new_paper_count": 0,
      "new_papers": [],
      "has_more": false
    },
    {
      "topic": "(\"finite field\" OR \"GF(2^m)\") AND (multiplication OR inversion OR squaring) AND (quantum OR reversible) AND (Toffoli OR CNOT)",
      "last_checked": "2026-12-15T09:50:21.555049+00:00",
      "new_paper_count": 0,
      "new_papers": [],
      "has_more": false
    },
    {
      "topic": "(superoptimization OR \"e-graph\" OR \"program synthesis\" OR \"automatic differentiation\") AND (\"reversible circuit\" OR \"quantum circuit\")",
      "last_checked": "2026-12-15T09:50:21.555049+00:00",
      "new_paper_count": 0,
      "new_papers": [],
      "has_more": false
    },
    {
      "topic": "(\"Berlekamp-Massey\" OR \"Reed-Solomon\" OR BCH OR \"error locator\") AND (quantum OR reversible) AND (gate OR Toffoli OR qubit)",
      "last_checked": "2026-12-15T09:50:21.555049+00:00",
      "new_paper_count": 0,
      "new_papers": [],
      "has_more": false
    }
  ]
}
