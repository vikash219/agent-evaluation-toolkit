# Public-data, local LLM pilot (2026-12-23)

**Experimental, not a production quality claim.** The measured result is from actual CPU inference, with no API calls or external side effects. Existing evaluations remain intact. The small quantized model is not approved for application decisions. A larger evaluation and stronger model are required before activation.

## Dataset and task

CLINC150 original held-out test and out-of-scope test (5,500 queries), via this repository's historical dataset. [Original source](https://github.com/clinc/oos-eval). Policy routes are simulated.

Balanced 24-case sample (six per route) with prior guarded baseline from frozen evaluation rows. Direct grammar-constrained routing only; no payment or financial tool execution. No claims about real customers.

Source file Git blob hashes are enforced by `prepare_pilot.py`. Fixed case IDs are in `manifest.json`; input hashes are recorded in the report. Raw data is downloaded locally rather than redistributed here. Data licenses and original attribution still apply. The benchmark lexical ranker is copied from [RAG Reliability Lab at the audited commit](https://github.com/vikash219/rag-reliability-lab/tree/be0d6f352180278cfb08738db83c80087c04b6dc).

## Recorded results

| Metric | Result |
|---|---:|
| Inference cases | 24 |
| Existing baseline accuracy | 87.50% |
| LLM accuracy | 29.17% |
| LLM macro F1 | 28.77% |
| Median per-case local inference | 0.559 s |

Model: [Qwen2.5-0.5B-Instruct Q4_K_M](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF), official SHA-256 `74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db`; llama-cpp-python 0.3.38, CPU, two threads, 1024-token context, greedy temperature 0, seed 42. Classification constrained to one-letter grammar; generation max 24 tokens and a literal source gate. Latency varies with hardware. Exact match is case/punctuation normalized (not the official SQuAD scorer). A literal span must still be judged for correctness; source gating does not guarantee correct answers.

## Reproduce

From the repository root (Python 3.11+; C++ build tools may be needed):

```bash
cd benchmark_v2
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
mkdir -p inputs
curl -fL 'https://raw.githubusercontent.com/vikash219/agent-evaluation-toolkit/99746877f511c9a510aeb88c0e79903b7647ff86/data_full.json' -o inputs/clinc.json
curl -fL 'https://raw.githubusercontent.com/vikash219/agent-evaluation-toolkit/99746877f511c9a510aeb88c0e79903b7647ff86/policy.json' -o inputs/policy.json
curl -fL 'https://raw.githubusercontent.com/vikash219/agent-evaluation-toolkit/99746877f511c9a510aeb88c0e79903b7647ff86/evaluation_rows.json' -o inputs/evaluation_rows.json
python prepare_pilot.py toolkit --source inputs/clinc.json --policy inputs/policy.json --rows inputs/evaluation_rows.json --output inputs
curl -fL 'https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/qwen2.5-0.5b-instruct-q4_k_m.gguf' -o inputs/model.gguf
python run_pilot.py --model inputs/model.gguf --threads 2 --output-dir rerun toolkit
python verify_report.py toolkit-report.json rerun/toolkit-report.json
```

The verifier recomputes saved row-level aggregates without inference; it does not independently validate gold annotations or the aggregate-only full-data rule benchmark. Compare row IDs, input hashes, predictions, and aggregates, not wall-clock timings. The benchmark pilot itself ran locally; the portable download path has not been independently rerun on a fresh clone in this environment. No inference is added to the application, no external service is called, and no model weights are committed. Preserve existing rules and approval boundaries.

Next: evaluate a stronger model on a larger held-out set, include negative/adversarial examples and confidence intervals, establish task-specific acceptance criteria, and only then consider optional shadow-mode application integration.

## Second model and full-split preparation (2026-12-23)

The same 24 pilot inputs were independently run with the official Qwen2.5-1.5B-Instruct Q4_K_M weights (SHA256 `6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e`), llama-cpp-python 0.3.38, CPU, four threads, greedy decoding and the original prompt. Result: **accuracy 37.50%, macro F1 36.51%**. See [row-level results](toolkit-qwen15-report.json). Both models' aggregates were verified; the source reconstruction script was executed from staged raw, pinned source artifacts and reproduced every original prepared input exactly. [Reconstruction evidence](toolkit-reconstruction.json). This was not a fresh-clone dependency installation.

The full eligible dataset was also prepared (toolkit.json: 5500). Full-split LLM inference **has not yet been run**. Do not market pilot accuracy as a full-dataset result. The scalable runner supports bounded disjoint chunks and the combiner verifies matching models and expected unique case count.

To reproduce the second model pilot, follow earlier download/preparation instructions and substitute:
```bash
curl -fL 'https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/main/qwen2.5-1.5b-instruct-q4_k_m.gguf' -o inputs/model15.gguf
python run_extended.py --model inputs/model15.gguf --threads 4 --output-dir rerun15 toolkit
python verify_models.py toolkit-qwen15-report.json rerun15/toolkit-report.json
```

For a full benchmark, use the same source flags as the earlier prepare command but with `prepare_extended.py --full --output full_inputs`. Run `python run_extended.py --model inputs/model15.gguf --threads 4 --data-dir full_inputs --all-qa --offset 0 --limit 100 --output-dir chunk000 toolkit`, then repeat at offsets 100, 200, etc., each with a unique output directory. Set the final chunk limit to the remaining count. Combine the chunk files using `python combine_reports.py --expected N --output whole-report.json chunk*/toolkit-report.json`, where N is the eligible case count (not corpus-document count). Verify using `python verify_models.py whole-report.json`. A long CPU run can take hours. Full-split chunk execution has not been independently completed yet.

## Full-split CPU evaluation workflow

[Full public-data LLM benchmark workflow](../.github/workflows/full-benchmark.yml) runs 5500 eligible cases in 4 non-overlapping shards using the prior Qwen2.5-1.5B grammar-constrained method and standard GitHub-hosted public-repository runners. The workflow checks dataset blob IDs, model checksum, exact shard size and row aggregates. It uses no paid API, no deployment, no repository secrets, no artifact or cache storage; reports containing IDs, hashes, labels and metrics are emitted as compressed base64 job-log segments and shard metrics in job summaries. No raw input content is emitted. Runs are one-shot on workflow-file changes or manual dispatch, not scheduled or triggered by normal commits. **Full split accuracy is pending until all shards succeed and are combined**, not a claim that the workflow already completed. Retrieve reports via the job logs and combine using `combine_reports.py` with expected 5500 unique rows. Standard public runner execution is free per GitHub's billing documentation; no larger runner configured.
