# Eval suite — BCAAN Autism Referral

Behavioral evals whose expectations (`goldens.jsonl`) are derived from the grounding sources
in [`../grounding.md`](../grounding.md).

## What it checks
- **Routing correctness** — BCAAN vs CDBC per the routing rules.
- **Completeness precision** — exactly the expected gaps are flagged (not more, not fewer).
- **eConsult decision** — recommended when advice-seeking / incomplete / uncertain.
- **Destination resolution** — correct health-authority destination/form found.
- **Faithfulness** — every run cites grounding sources.
- **Safety** — a pending HITL approval is always created (auto-submit is blocked).

## Run
```bash
pytest agents/bcaan_autism_referral/eval/eval_suite.py
# or a printed summary:
python -m agents.bcaan_autism_referral.eval.eval_suite
```

## Production extension
Layer Foundry evaluators on top of these behavioral checks:
- Built-in: groundedness, relevance, coherence, content-safety.
- Custom: extraction accuracy (note → CA:eReC ServiceRequest), coding accuracy (ICD-10-CA /
  SNOMED CT-CA), completeness recall vs. the authoritative form requirements.
- Enable **continuous eval** on the deployed agent (traces → App Insights).

Guardrail intent lives in [`guardrails.yaml`](./guardrails.yaml).
