# MCP alerts — arXiv topic watches (2026-12-02 23:45 UTC)

Produced mechanically by `harness/mcp_pulse.py` (same code path as the `arxiv` MCP `check_alerts` tool). Topics are registered with `arxiv.watch_topic`; add more with the MCP tool, not by editing `watched_topics.json`.

{
  "status": "success",
  "checked_topics": 8,
  "alerts": [
    {
      "topic": "\"quantum circuit compilation\" AND (\"T-count\" OR \"Toffoli\")",
      "last_checked": "2026-12-01T09:29:55.299379+00:00",
      "new_paper_count": 0,
      "new_papers": [],
      "has_more": false
    },
    {
      "topic": "\"dyadic\" AND (\"phase\" OR \"rotation\") AND (quantum OR circuit)",
      "last_checked": "2026-12-01T09:29:55.299379+00:00",
      "new_paper_count": 0,
      "new_papers": [],
      "has_more": false
    },
    {
      "topic": "\"non-Clifford\" AND (\"gate synthesis\" OR \"resource estimation\" OR \"compilation\")",
      "last_checked": "2026-12-01T09:29:55.299379+00:00",
      "new_paper_count": 3,
      "new_papers": [
        {
          "id": "2612.01970",
          "versioned_id": "2612.01970v1",
          "title": "Distilling magic states with a two-qubit stabilizer code",
          "authors": [
            " Yiding",
            " Zhang",
            "Yunzhe Zheng",
            "Aleksander Kubica"
          ],
          "abstract": "Magic state distillation (MSD) is a key ingredient of fault-tolerant quantum computation. A natural question is to identify the smallest MSD protocol. For protocols based on qubit stabilizer codes, the smallest known protocol so far uses a $[\\![3, 1, 1]\\!]$ code. Here, we introduce a smaller MSD protocol that uses a $[\\![2, 1, 1]\\!]$ repetition code and show it is the unique MSD protocol based on two-qubit stabilizer codes. We characterize its distillation performance and show that certain noisy inputs can be distilled into the non-stabilizer target state $\\cos(\u03b8_\\star/2)|0\\rangle+\\sin(\u03b8_\\star/2)|1\\rangle$, with $\u03b8_\\star\\approx0.996$. We further show that adding the rotation associated with this state to Clifford+$T$ reduces gate synthesis costs. Numerically, single-qubit synthesis requires fewer non-Clifford gates on average at the same accuracy. Finally, we study its logical-level distillation performance using the $[\\![7, 1, 3]\\!]$ Steane code under circuit-level noise.",
          "categories": [
            "quant-ph"
          ],
          "published": "2026-12-01T14:54:53Z",
          "url": "https://arxiv.org/pdf/2612.01970v1",
          "resource_uri": "arxiv://2612.01970"
        },
        {
          "id": "2612.02257",
          "versioned_id": "2612.02257v1",
          "title": "Real-time decoding of quantum kirigami for fast computation with a high-rate code",
          "authors": [
            "Natalie C. Brown",
            "Elijah Durso-Sabina",
            "David T. Stephen",
            "Esha Swaroop",
            "Simon Burton",
            "Cameron Foltz",
            "Kartik Singhal",
            "Jim Walker",
            "Neal Erickson",
            "Jake Arkinstall",
            "Bruce Evans",
            "Kyle Hoffman",
            "Joan Dreiling",
            "Michael Mills",
            "Annie Park",
            "Adam Reed",
            "Richard Morrison",
            "Isobel Hooper",
            "Chester Wringe",
            "Will Angenent",
            "Justin G. Lietz",
            "Muyuan Li",
            "Ben Howe",
            "Alex Chernoguzov",
            "Andrew C. Potter"
          ],
          "abstract": "We perform an end-to-end demonstration of universal fault-tolerant quantum computation (FTQC) utilizing a high-rate quantum low-density parity check (qLDPC) code. A low-latency link connects Quantinuum Helios, a 98-qubit trapped-ion quantum processor, to an NVIDIA GPU that runs belief propagation with ordered-statistics decoding (BP+OSD) in real time. Data qubits are encoded in Bring's code, a [[30,8,3]] hyperbolic surface code belonging to a family of constant-encoding-rate qLDPC codes. We reduce time overheads of FTQC through a combination of fast automorphism and fold-transversal gates, and spacetime-correlated decoding that amortizes the cost of repeated syndrome extraction over a logical circuit. Non-Clifford operations are implemented using resource states prepared in a [[7,1,3]] color code using a Hadamard-measurement circuit, followed by gate-teleportation via code-surgery using a universal adapter construction. We refer to this combination of code folding and cutting (surgery) as \"quantum kirigami\", and develop and benchmark a Pauli-steering method for compiling multi-qubit Clifford and non-Clifford operations into the native code operations.",
          "categories": [
            "quant-ph"
          ],
          "published": "2026-12-01T17:21:53Z",
          "url": "https://arxiv.org/pdf/2612.02257v1",
          "resource_uri": "arxiv://2612.02257"
        },
        {
          "id": "2612.02264",
          "versioned_id": "2612.02264v1",
          "title": "Resource-efficient quantum simulation of $(2+1)$-dimensional $\\mathbb{Z}_d$ lattice gauge theory using qudits",
          "authors": [
            "Samuel Godwood",
            "Do\u011fa Murat K\u00fcrk\u00e7\u00fco\u011flu",
            "Gabriel N. Perdue",
            "Alessandro Roggero"
          ],
          "abstract": "Qudits provide a natural representation of local Hilbert spaces of dimension $d>2$, but whether they offer a fault-tolerant resource advantage over qubit encodings remains an open question. We investigate this question for $(2+1)$-dimensional $\\mathbb{Z}_d$ lattice gauge theories with odd prime $d$ by constructing qudit and qubit block encodings and comparing their resource costs through qubitization and quantum signal processing (QSP). For a lattice with $N_\\square$ plaquettes, our qudit construction requires $\u0398(N_\\square)$ qudit Toffoli gates per controlled walk-operator query, with no leading dependence on $d$, compared with $\u0398(N_\\square \\log d)$ Toffoli gates for our qubit construction. Both constructions encode the same operator $A=-H/\u03bb$ with the same normalisation $\u03bb$, ensuring that a fixed QSP prescription requires the same number of controlled walk-operator queries. The per-query resource separation therefore carries over to real-time evolution, yielding a qubit-to-qudit non-Clifford cost ratio that grows as $\u0398(\\log d)$ at fixed lattice size. We extend the analysis to gauge fields coupled to fixed-length Higgs matter and find that the same asymptotic separation persists. Under our compilation and rotation-synthesis models, at $N_\\square=1024$ the qubit-to-qudit non-Clifford cost ratios are $17.9$ for $d=3$ and $29.2$ for $d=5$ in the pure-gauge case, and $12.9$ and $20.1$, respectively, with Higgs matter. These findings highlight the potential of qudits to reduce non-Clifford costs in fault-tolerant quantum simulation.",
          "categories": [
            "quant-ph",
            "hep-lat"
          ],
          "published": "2026-12-01T17:27:42Z",
          "url": "https://arxiv.org/pdf/2612.02264v1",
          "resource_uri": "arxiv://2612.02264"
        }
      ],
      "has_more": false
    },
    {
      "topic": "\"quantum decoder\" AND (\"LDPC\" OR \"surface code\" OR \"matching\") AND (decoder OR \"failure probability\")",
      "last_checked": "2026-12-01T09:29:55.299379+00:00",
      "new_paper_count": 0,
      "new_papers": [],
      "has_more": false
    },
    {
      "topic": "\"quantum state preparation\" AND (\"resource estimation\" OR \"amplitude\") AND (circuit OR compilation)",
      "last_checked": "2026-12-01T09:29:55.299379+00:00",
      "new_paper_count": 0,
      "new_papers": [],
      "has_more": false
    },
    {
      "topic": "\"tensor network\" AND (\"contraction\" OR \"hyperoptimized\") AND (cost OR complexity)",
      "last_checked": "2026-12-01T09:29:55.299379+00:00",
      "new_paper_count": 0,
      "new_papers": [],
      "has_more": false
    },
    {
      "topic": "\"relative phase\" AND Toffoli AND (circuit OR \"gate count\")",
      "last_checked": "2026-12-01T09:29:55.299379+00:00",
      "new_paper_count": 0,
      "new_papers": [],
      "has_more": false
    },
    {
      "topic": "\"quantum signal processing\" AND (phase OR rotation) AND (approximation OR \"discrete phase\")",
      "last_checked": "2026-12-01T09:29:55.299379+00:00",
      "new_paper_count": 0,
      "new_papers": [],
      "has_more": false
    }
  ]
}
