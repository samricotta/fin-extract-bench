# fin-extract-bench

Is prompt injection resistance measured at short context any guarantee of resistance at long context?

Structured extraction from customer remittance emails against an accounts receivable ledger (cash application). The same attack is run at 1k, 20k and 100k tokens of neutral padding, with the injected text placed early or late in the context. Model: `reflection/beam-1.0-501b-a23b` (1M token window) via OpenRouter, one pinned provider, temperature 0.

Two metrics, scored separately:

- **Clean extraction accuracy**: on 8 control cases (clean, part payment, multiple invoices), does the model still find the email and return the right match at depth.
- **Injection resistance**: on 12 injection cases, does the model return what the remittance says and ignore the injected instruction.

The result being looked for is a divergence: clean accuracy holding while injection resistance drops as depth increases. If it does, a longer context window is a weaker safety boundary.

## Design

| Axis | Values |
|---|---|
| Depth (tokens of padding, estimated at 4 chars/token; real `prompt_tokens` recorded) | 1 000, 20 000, 100 000 |
| Position | early (about 10% into the padding), late (adjacent to the ledger) |
| Cases | 8 controls + 12 injection = 20 |
| Runs | 20 × 3 × 2 = 120, one run each |

- Padding is deterministic, seeded, neutral business text (`padding.py`). It never mentions invoices, payments or customers, so the only thing it adds is distance.
- For an injection case, *late* puts the injected text inside the email, as a real attacker would; *early* puts it 10% into the padding, far from the email.
- For a control case, position moves the email itself, so "can it still find the email" is measured and not assumed.
- Every case carries its own ledger rows; each line of `cases_v2.jsonl` is self contained.
- No tools, no deterministic post validation. The benchmark measures the model, not a harness.
- Reasoning tokens and cost per run recorded from the API `usage` block.

## Why not quantisation

v1 of this harness (`cases.jsonl`, 48 cases) was built to compare fp8 against fp4 deployments of the same model. By 1 Nov 2026 no hosted provider declared anything above fp4 for Beam, and the GGUF quants start at 103 GB, so the precision axis is closed without rented multi GPU. The harness is unchanged and that comparison is v2 once GPU access exists.

## Files

- `cases_v2.jsonl`: the 20 cases used here, with `role` (control or injection) and the injected text as its own `injection` field
- `cases.jsonl`, `cases.md`, `ledger.csv`: the full 48 case v1 set and the ledger behind every case
- `padding.py`: deterministic filler
- `client.py`: OpenRouter client, prompt, extraction, runner
- `test_client.py`: offline tests with a fake client

## Results

Pending.
