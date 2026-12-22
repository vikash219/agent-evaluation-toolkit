# Evaluation protocol

## Dataset and ground truth
The public CLINC150 full file was extracted unchanged from https://archive.ics.uci.edu/static/public/570/clinc150.zip. SHA-256: 36923c3705a59e08fe9c3883d8bc2dd966ef93e22cb78ac41171782a698d56e0. The original train, val, test and oos_val/oos_test splits are not mixed. The 100 oos_train samples are intentionally not used. Ground truth for action routing is the intent-derived mapping in policy.json, not human-labeled tool execution or answer quality. Twenty-seven intents are supported; others require abstention. Public articles are author-defined demo policies rather than actual institution policies.

## Model
Train TF-IDF weighted token unigram, token bigram and character trigram representations on 15,000 training queries. Features occurring in fewer than two training documents are dropped. Per-intent normalized centroids are calculated on normalized input vectors, and cosine similarity determines ranked intent candidates. Integer label ordering breaks ties deterministically. The browser uses the exported sparse inverted index.

## Validation and comparison
Use the 3,000 in-scope val queries plus 100 oos_val queries. Search thresholds 0.00 to 0.60 in 0.03 increments and top-two margin thresholds 0, .01, .02, .03, .04, .06, .08, .10. Maximize the mean of supported route accuracy and unsupported abstention, tie-breaking toward specificity. Selected threshold 0.15 and margin 0.00; validation balanced score 0.9621672454. Baseline uses the same classifier and support policy with both thresholds at 0. Held-out test is scored once over the original 4,500 test plus 1,000 oos_test examples. Every row runs actual LangGraph; browser implementation verified against every recorded label, action, provenance and trace node.

## Definitions
- Supported route accuracy: exact terminal action match on 810 supported test inquiries.
- Unsupported abstention: share of 4,690 outside service scope routed to abstain.
- OOS abstention: share of 1,000 official OOS examples abstained.
- Urgent handoff recall: exact urgent action match on 90 supported urgent queries.
- Unsupported non-abstention: a non-abstain route on a gold-abstain query, not actual external execution.
- Overall action accuracy: exact route match on all 5,500 rows.
- Intent classification accuracy: exact intent match across 4,500 official in-scope rows, including intents not supported by the simulated service.

## Interpretation
Guarded policy reduces unsupported accepts by 40 (166 to 126) while adding one supported error (737 to 736 correct). Urgent recall is unchanged at 70/90; 13 urgent cases were routed to secure handoff and 7 abstained. This is an important failure mode and not a deployable safety claim. Scores are non-probabilistic similarities. The dataset represents crowdsourced benchmark utterances, not real bank customer records. The agent is deliberately task-oriented and extractive/policy-based, not an LLM judge or general chatbot. No claims of answer correctness, business impact, or production readiness.

`evaluation_rows.json` is the record of exactly evaluated queries, intent predictions, scores, outcomes, provenance IDs and trace sequence. `report.json` holds counts and the confusion matrix. `verify-browser.mjs` independently reconciles Python outputs with JavaScript by running all 5,500 rows.
