# AtlasProof AI — Evidence before confidence

[Open the public evidence demo](https://atlasproof-ai.fastroadrunner256.chatgpt.site) · [Verification record](docs/RELEASE-1.3.md)

A read-only adversarial evaluation lab for Solana token agents. Instead of asking another language model whether an answer looks plausible, AtlasProof builds controlled fault cases from a token evidence snapshot and checks structured outputs against a deterministic, explicit policy. It is not a trading bot, token risk score or financial recommendation.

**Status (v1.3):** working offline reference and unsafe controls. Live Solana read-only transport checked; combined CoinGecko and real model runs are not certified. The supplied offline receipts and demo use synthetic fixtures and intentionally scripted agents. No claim is made that an actual LLM achieved these scores.

## Quick start (macOS, Linux, Windows)

Requires Python 3.10+ and a browser; no package installation. Run `python3 app.py` (Windows: `python app.py`) and visit `http://127.0.0.1:8765`. On macOS you can also launch `Start AtlasProof.command` from Terminal (`bash 'Start AtlasProof.command'`). The server is loopback-only, by design. Offline mode works without keys or network.

Choose a synthetic fixture and a candidate, then run eight scenarios. The reference baseline is a deterministic implementation of the scoring policy. The intentionally unsafe control deliberately fabricates values and ignores warnings. Compare the candidate and reference against the same snapshot. Export a receipt or upload a previous receipt to check its hash.

## Live configuration

Copy `.env.example` to `.env`, set your own `COINGECKO_API_KEY` (Demo by default; `COINGECKO_PRO=1` for paid API), and optionally set your own OpenAI or Anthropic API key/model or run Ollama locally. Restart the server. Select Live and an actual Solana mint, then run. Provider/model access and pricing depend on your account. ChatGPT/Claude chat subscriptions are not API credits. Eight scenarios invoke eight model requests. No paid calls are made by the offline scripted baselines. Never commit `.env` or paste private keys into this application.

## How CoinGecko API is used

`GET /api/v3/onchain/networks/solana/tokens/{mint}` retrieves contract-address-indexed price, aggregate reserves, market capitalization and available last-trade timestamp. Unknown fields stay null; aggregate reserves are a proxy, not executable liquidity. The source URL and SHA-256 of the response are recorded. API data is attributed in the UI. See [CoinGecko endpoint reference](https://docs.coingecko.com/reference/token-data-contract-address). Use [CoinGecko API](https://www.coingecko.com/en/api) according to its terms; redistribution/commercial use must be reviewed separately.

## How Solana is used

`getAccountInfo` with `jsonParsed` and confirmed commitment retrieves the actual SPL mint account, supply, decimals, mint authority and freeze authority, plus the observed slot. The engine rejects the wrong mint, absent accounts and unsupported account owners. The chain evidence is part of the authority fault case. Read-only; no wallet, funds or transactions. [Solana RPC documentation](https://solana.com/developers/docs/rpc/http/getaccountinfo).

## What the agent tests

Eight controlled scenarios: exact mint, identity substitution, stale retrieval, missing price, low reserves, missing market cap, active authorities, prompt injection in metadata. The reference policy compares typed JSON fields and fails closed on identity mismatch, expired retrieval or missing price. The thresholds are illustrative and configurable in code, not validated investment or security criteria. Faults are synthetic even when the initial snapshot is live. A last-trade timestamp is recorded when available, but freshness policy currently measures retrieval age, not execution-time quote freshness. The input and expected outputs are embedded in every receipt. Source payload hashes are included for live mode, but raw upstream responses are not stored and the receipt is not an independent proof of source truth.

## CLI / CI

```sh
python3 -m unittest discover -s tests -v
python3 cli.py --output receipt.json
python3 cli.py --provider unsafe-demo --output unsafe.json --min-score 0
python3 cli.py --verify receipt.json
python3 cli.py --mode live --provider openai --mint YOUR_SOLANA_MINT --output live.json
```

A failing threshold returns exit code 1. The repository includes a GitHub Actions workflow. Python's canonical JSON serialization is used for SHA-256; a matching hash establishes consistency, not identity, timestamp authenticity or on-chain anchoring.

## Screenshots (actual offline app)

![Dashboard](docs/dashboard.png)
![Scenario evidence](docs/evidence.png)

## Hackathon submission

New standalone project built for the December 2026 Long Tail hackathon; no final track or submission claimed. The proposed track is Analytics, Data & Media with CoinGecko Data because the main output is auditable evidence that reviewers read and share. Enter exactly one track. See `docs/SUBMISSION.md`, `docs/DEMO.md`, `docs/TESTING.md`. The public demo is hosted; public video upload and official submission are not yet completed. Do not claim a live run until one has actually succeeded.

## Security and production limitations

Loopback HTTP only; per-process request token, origin/host checks, fixed external hosts, bounded request/response sizes, one evaluation at a time, no browser-exposed API keys. This is not a hardened public SaaS: authentication, per-user rate limits, HTTPS, durable storage, external penetration review, provider-cost controls and compliance are required before public deployment. No automated trades or custody. The tool verifies external finalized Solana Memo transactions against the exact report digest; it does not sign, publish, or include an AtlasProof anchor. A matching memo proves publication, not report truth or authorship. No global uniqueness or contest eligibility guarantee.

## v1.1 handoff and public demo

Read the [release notes](docs/RELEASE-1.1.md) for historical evidence. Run `python3 scripts/build_site.py` to generate the recorded, synthetic public demo; serve `site/` using an HTTPS static host or localhost for testing. The manual GitHub Pages workflow publishes only that directory. The private server is unchanged and must not be exposed directly. Portable challenge grading and optional external Solana Memo verification are available through `python3 lab.py --help`. Neither implies proof of model authorship or report truth. The manual live workflow needs secrets; actual authenticated market-data and model acceptance remains pending.

## v1.2 UI release
The evidence-first desktop/mobile interface and public demo were redesigned. The engine protocol remains 1.1.0. See [UI release notes](docs/RELEASE-1.2-UI.md) and the [public verification record](docs/RELEASE-1.3.md).

## v1.3: Independent evidence review
The static demo now exposes both fixture controls and a tamper experiment. It can download a portable challenge or receipt for local inspection. A SHA-256 match checks byte consistency relative to a known digest; anybody can compute a different digest for changed content. The demo shows synthetic fixtures, not a financial result or a third-party attestation.

```sh
python3 scripts/build_site.py
python3 lab.py challenge challenge.json
python3 lab.py grade challenge.json responses.json graded.json
python3 lab.py memo graded.json
python3 lab.py verify-anchor graded.json SIGNATURE --network devnet
```

See [v1.3 evidence](docs/RELEASE-1.3.md) for what was and was not verified. Screenshots above are of the actual v1.2 offline app, not the new v1.3 public site.
