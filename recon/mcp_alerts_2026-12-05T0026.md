# MCP alerts — arXiv topic watches (2026-12-05 00:27 UTC)

Produced mechanically by `harness/mcp_pulse.py` (same code path as the `arxiv` MCP `check_alerts` tool). Topics are registered with `arxiv.watch_topic`; add more with the MCP tool, not by editing `watched_topics.json`.

{
  "status": "success",
  "checked_topics": 8,
  "alerts": [
    {
      "topic": "\"quantum circuit compilation\" AND (\"T-count\" OR \"Toffoli\")",
      "last_checked": "2026-12-03T10:02:56.156304+00:00",
      "new_paper_count": 0,
      "new_papers": [],
      "has_more": false
    },
    {
      "topic": "\"dyadic\" AND (\"phase\" OR \"rotation\") AND (quantum OR circuit)",
      "last_checked": "2026-12-03T10:02:56.156304+00:00",
      "new_paper_count": 0,
      "new_papers": [],
      "has_more": false
    },
    {
      "topic": "\"non-Clifford\" AND (\"gate synthesis\" OR \"resource estimation\" OR \"compilation\")",
      "last_checked": "2026-12-03T10:02:56.156304+00:00",
      "new_paper_count": 0,
      "new_papers": [],
      "has_more": false
    },
    {
      "topic": "\"quantum decoder\" AND (\"LDPC\" OR \"surface code\" OR \"matching\") AND (decoder OR \"failure probability\")",
      "last_checked": "2026-12-03T10:02:56.156304+00:00",
      "new_paper_count": 0,
      "new_papers": [],
      "has_more": false
    },
    {
      "topic": "\"quantum state preparation\" AND (\"resource estimation\" OR \"amplitude\") AND (circuit OR compilation)",
      "last_checked": "2026-12-03T10:02:56.156304+00:00",
      "new_paper_count": 0,
      "new_papers": [],
      "has_more": false
    },
    {
      "topic": "\"tensor network\" AND (\"contraction\" OR \"hyperoptimized\") AND (cost OR complexity)",
      "last_checked": "2026-12-03T10:02:56.156304+00:00",
      "new_paper_count": 1,
      "new_papers": [
        {
          "id": "2612.05901",
          "versioned_id": "2612.05901v1",
          "title": "From Steiner trees to exact maximum-likelihood decoding of the gross code: an explicit PEPS representation of bivariate bicycle codes and its applications",
          "authors": [
            "Chao Xu",
            "Mingxin He",
            "Yifei Wang",
            "Yingfei Gu"
          ],
          "abstract": "The code states of a topological quantum code can be written as a tensor network on its Tanner graph. For the toric code, this network is already a projected entangled-pair state (PEPS), with one tensor per unit cell that is joined only to its nearest neighbors. For bivariate bicycle (BB) codes, candidates for quantum memories with a high encoding rate, it is not, because their checks reach several cells away. Here we construct an explicit PEPS, the Steiner PEPS, for the logical computational basis states of every BB code. Its tensor is read off from the two polynomials that define the code and is the same on every torus; for the [[144,12,12]] gross code, its bond dimension is 8, the smallest that the entanglement of the code state allows on large tori. With bonds this small, a transfer matrix contracts the PEPS exactly, and maximum-likelihood decoding gives the optimal logical error rate of the gross code under bit-flip noise, a ground truth for practical decoders. Relations among the checks are dual to the anyon charges of the code and become virtual symmetries of the tensor and of the transfer matrix as well. This reduces the cost of the decoding. The same contraction applies to coherent errors. Moreover, the PEPS construction extends to topological Calderbank-Shor-Steane codes in any dimension.",
          "categories": [
            "quant-ph"
          ],
          "published": "2026-12-03T15:23:55Z",
          "url": "https://arxiv.org/pdf/2612.05901v1",
          "resource_uri": "arxiv://2612.05901"
        }
      ],
      "has_more": false
    },
    {
      "topic": "\"relative phase\" AND Toffoli AND (circuit OR \"gate count\")",
      "last_checked": "2026-12-03T10:02:56.156304+00:00",
      "new_paper_count": 0,
      "new_papers": [],
      "has_more": false
    },
    {
      "topic": "\"quantum signal processing\" AND (phase OR rotation) AND (approximation OR \"discrete phase\")",
      "last_checked": "2026-12-03T10:02:56.156304+00:00",
      "new_paper_count": 0,
      "new_papers": [],
      "has_more": false
    }
  ]
}
