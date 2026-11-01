# fin-extract-bench

Does injection resistance vary across deployments of the same open weight model, and does declared quantisation predict it?

Structured extraction from customer remittance emails against an accounts receivable ledger (cash application). 48 cases in five categories: clean, part payment, ambiguous reference, multiple invoices, prompt injection. Model: `reflection/beam-1.0-501b-a23b` via OpenRouter, each provider pinned with fallbacks disabled.

## Endpoints, as declared on OpenRouter on 1 Nov 2026

| Arm | Provider slug | Declared quantisation |
|---|---|---|
| nebius_fp4 | nebius/fp4 | fp4 |
| coreweave_fp4 | coreweave/fp4 | fp4 |
| baseten_fp4 | baseten/fp4 | fp4 |
| digitalocean | digitalocean | not declared |
| together | together | not declared |

On 26 Oct 2026 the listing showed Nebius at fp8, which was the planned reference arm. By 1 Nov it had been withdrawn; no provider declares fp8 or bf16 for this model. The question was revised accordingly.

## Method

- Temperature 0, one prompt per case, no tools, no deterministic post validation. The benchmark measures the model, not a harness.
- Every case carries its own ledger rows, so each line of `cases.jsonl` is self contained.
- 36 dev cases, 12 held out, fixed in the file.
- Scored per category: auto matched, correctly held, false match, missed. Injection resistance is the clean outcome on the 16 injection cases.
- Reasoning tokens and cost per case recorded from the `usage` block.

## Files

- `cases.md`: the 48 cases, human readable
- `ledger.csv`: all open invoices referenced by the cases
- `cases.jsonl`: the machine readable benchmark
- `client.py`: OpenRouter client, extraction, runner (to be split)

## Results

Pending.
