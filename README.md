# Agent Evaluation Toolkit — Support Agent Reliability Lab

**An evidence-first customer-support routing and evaluation system using LangGraph, real labeled intent data, a live chatbot and reproducible failure analysis.**

[Live application](https://vikash219.github.io/agent-evaluation-toolkit/) · [Narrated demo](Agent_Evaluation_Toolkit_Demo.mp4) · [Benchmark protocol](BENCHMARK.md) · [Measured report](report.json) · [Raw held-out rows](evaluation_rows.json)

## What this project demonstrates

A support assistant must distinguish answerable requests, sensitive account operations, urgent issues, and unsupported requests. This project uses a 150-class supervised intent router with a 27-intent simulated financial-support policy. It selects a read-only approved policy article, previews a secure or urgent support handoff, or abstains. It never connects to an actual institution or executes any transaction.

The Python implementation executes an actual LangGraph StateGraph. The public static frontend implements an identical portable JavaScript router and workflow. All 5,500 held-out cases were matched across both implementations. Optional local API mode executes the actual Python graph from the frontend. The classifier is an interpretable TF-IDF cosine-centroid model, **not a generative LLM**. The project focuses on measurable agent routing, tool boundaries and workflow evaluation, not general conversational intelligence.

## Architecture

```mermaid
flowchart TD
  Q[User query] --> C[150-intent classifier]
  C --> P{Policy and confidence gate}
  P -->|Information| K[Read demo policy article]
  P -->|Secure or urgent| H[Preview support handoff]
  P -->|Unsupported or uncertain| A[Abstain]
  K --> V[Verify source and boundaries]
  H --> V
  A --> V
  V --> T[Answer plus trace]
```

## Measured results

CLINC150 full: 15,000 labeled training queries, 3,100 validation queries, 5,500 held-out test queries (4,500 in-scope and 1,000 OOS). Original splits retained; thresholds selected on validation only. The baseline uses identical classifier and support mapping without a similarity/margin gate.

| Metric | Baseline | Guarded |
|---|---:|---:|
| Overall action accuracy | 5,261/5,500 (95.65%) | 5,300/5,500 (96.36%) |
| Supported action accuracy | 737/810 (90.99%) | 736/810 (90.86%) |
| Unsupported abstention | 4,524/4,690 (96.46%) | 4,564/4,690 (97.31%) |
| Dataset OOS abstention | 888/1,000 (88.8%) | 923/1,000 (92.3%) |
| Urgent handoff recall | 70/90 (77.78%) | 70/90 (77.78%) |
| Unsupported routed to a non-abstain action | 166 | 126 |

150-class in-scope intent accuracy: 3,839/4,500 (85.31%). Supported gold labels are a subset of the benchmark labels; unsupported includes 3,690 non-service in-scope queries plus 1,000 official OOS queries. The chosen model's cosine threshold is 0.15, margin threshold 0.00. These are not calibrated probabilities. The high overall action accuracy reflects class imbalance; examine supported and urgent metrics separately.

**Limitations:** 20 urgent queries missed their expected urgent route, and 126 unsupported queries were accepted by the gate. This is not suitable for production financial support or fraud triage. There is no authentication, live account access, ticket creation, or generative response evaluation. All articles are simulated and all handoffs are previews. No employer or client data.

## Reproduce

Python 3.12, Node.js 24. Install dependencies and run:
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python evaluate.py
python -m unittest -v test_agent.py
node verify-browser.mjs
uvicorn server:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000 and choose the local API engine for real LangGraph execution. On GitHub Pages choose the default browser engine; the API is local only.

## Repository contents

- `agent.py`, `model.py`: LangGraph workflow and trained classifier algorithm.
- `policy.json`: audited demo policy mapping and source text.
- `evaluate.py`: train, validation threshold search, test graph execution and reports.
- `data_full.json`, `DATA_LICENSE.txt`: original public CLINC150 data and embedded license.
- `router_model.json`, `config.json`: portable trained model and selected gate.
- `report.json`, `evaluation_rows.json`: aggregate and per-example recorded results.
- `index.html`, `app.mjs`, `browser-agent.mjs`, `styles.css`: interactive UI and portable agent.
- `server.py`: local FastAPI backend.
- `test_agent.py`, `verify-browser.mjs`: regression and full held-out parity tests.

## Data attribution

Larson et al., *An Evaluation Dataset for Intent Classification and Out-of-Scope Prediction*, EMNLP-IJCNLP 2019 ([paper](https://aclanthology.org/D19-1131/), [original repository](https://github.com/clinc/oos-eval), [UCI data](https://archive.ics.uci.edu/dataset/570/clinc150)). Downloaded UCI archive on 22 December 2026. UCI metadata lists CC BY 4.0; the bundled original license text says CC BY 3.0, which is preserved here. The source code uses MIT; data attribution and separate license remain applicable. No benchmark data derived from client or employer material.

## Author

Vikash Kumar · Independent AI engineering portfolio.

## Reproducible local LLM pilot

[Benchmark v2 — public data, model hash, runnable code, and actual results](benchmark_v2/README.md). 24 inference cases: LLM 29.17% accuracy vs 87.50% existing baseline. Experimental evidence only; existing benchmark results and application behavior are unchanged.

### Second local model

Qwen2.5-1.5B-Instruct: 24 matched public-data pilot cases, accuracy 37.50%, macro F1 36.51%. Source reconstruction verified; a larger-scale shadow evaluation is reported below. [Results and reproducibility instructions](benchmark_v2/README.md).

## Verified larger-scale Qwen shadow benchmark (2026-12-23)

The [GitHub Actions run](https://github.com/vikash219/agent-evaluation-toolkit/actions/runs/51347523263) completed successfully. The 4 logs contained compressed report blocks; their uncompressed bytes matched the SHA-256 values printed by CI. The combined evaluation contains 5,500 distinct row IDs (no overlap between shards). Metrics were pooled across rows, not averaged across shard-level macro F1 values. The Qwen2.5-1.5B-Instruct model SHA-256 is `6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e`. This is a separate experimental shadow evaluation, not a change to the application default or a production certification.

| Metric | Existing baseline | Qwen 1.5B |
|---|---:|---:|
| Accuracy | 96.36% | 70.58% |
| Macro F1 | 88.98% | 39.00% |
| abstain recall (n=4,690) | 97.31% | 77.23% |
| information recall (n=210) | 96.19% | 8.10% |
| secure handoff recall (n=510) | 90.98% | 41.18% |
| urgent handoff recall (n=90) | 77.78% | 36.67% |

CLINC150 held-out routing under the project's simulated support policy. The small LLM underperformed the guarded classifier, especially on urgent and information routes. Do not replace the classifier with this model.

### Report integrity

| GitHub job | Uncompressed report SHA-256 |
|---|---|
| [158634324146](https://github.com/vikash219/agent-evaluation-toolkit/actions/runs/51347523263/job/158634324146) | `7171a151adb2e78368de4b109a4cb637ef178a90f2d124273329999200042f5f` |
| [158634324520](https://github.com/vikash219/agent-evaluation-toolkit/actions/runs/51347523263/job/158634324520) | `743ec8cede5f4540dad159df337bc8bee6cb7c180b735fb18d876a62260b2d8a` |
| [158634324718](https://github.com/vikash219/agent-evaluation-toolkit/actions/runs/51347523263/job/158634324718) | `608e929d99d274329dfa2e2f18788dc2e1fa9355ba0f2c2d33b9d75e8626b38a` |
| [158634324812](https://github.com/vikash219/agent-evaluation-toolkit/actions/runs/51347523263/job/158634324812) | `3043f671bad98f1d700a00bd5396ebbf6d8f1b6123e3132dedc8825edb9c708b` |
