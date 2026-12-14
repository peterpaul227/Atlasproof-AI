# v1.1 release / verification notes

This version adds a portable agent challenge and grader (`portable.py`, `lab.py`), read-only external Solana Memo verification (`anchor.py`), a key-free static public evidence demo (`site/`), a generator, manual GitHub Pages workflow, manual live-acceptance workflow and operator handoff. No external accounts were changed. No funds spent.

## Executed locally
- Python unittest: 43/43 passed; see `test-results-v1.1.txt`.
- Static report data: generated from actual scripted fixture runs; canonical bytes and receipt hashes checked by Python. JavaScript syntax checked with `node --check site/demo.js`.
- Public-demo browser harness: timed out in restricted environment; not passed or certified. Re-run in a normal browser. Previous v1.0 local bridge test evidence and video remain in docs; they do not prove v1.1 browser acceptance.
- Anchor RPC tests are mocked; no transaction created and no live anchor verified.
- All external adapters still require a real live acceptance run; no real API results or AI scores claimed.
- GitHub Actions and Pages workflows prepared, not executed remotely. The hosted demo is a recorded fixture review, not a live-agent service.

## Portable evaluation
`python3 lab.py challenge challenge.json` exports eight scenario inputs and the policy. Provide only that bundle to the candidate agent and ask for a JSON object mapping each case ID to its answer object. Save the responses as `responses.json`. `python3 lab.py grade challenge.json responses.json graded.json` grades against the deterministic policy; exit 1 if any case fails. Imported responses are self-reported, not proof of model execution. Challenges and receipts use self-consistent hashes, not authenticated signatures.

## External anchoring
`python3 lab.py memo graded.json` emits `atlasproof:sha256:<hash>`. An independently signed finalized Solana Memo transaction may be verified using `python3 lab.py verify-anchor graded.json SIGNATURE --network devnet`. This does not sign, publish, or verify authorship/truth. A real anchor is not included.
