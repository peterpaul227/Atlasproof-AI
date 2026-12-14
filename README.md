# AtlasProof AI — Evidence before confidence

[Open the public evidence demo](https://atlasproof-ai.fastroadrunner256.chatgpt.site) · [Verification record](docs/RELEASE-1.3.md)

A read-only adversarial evaluation lab for Solana token agents. Instead of asking another language model whether an answer looks plausible, AtlasProof builds controlled fault cases from a token evidence snapshot and checks structured outputs against a deterministic, explicit policy. It is not a trading bot, token risk score or financial recommendation.

**Status (v1.3):** the [keyless live acceptance](docs/LIVE-ACCEPTANCE.md) completed end to end using a CoinGecko quote, GeckoTerminal reserves and a Solana mainnet mint account. The score is from the scripted reference control, not an actual LLM. The hosted demo still uses clearly labeled synthetic fixtures.

## Quick start (macOS, Linux, Windows)

Requires Python 3.10+ and a browser; no package installation. Run `python3 app.py` (Windows: `python app.py`) and visit `http://127.0.0.1:8765`. On macOS you can also launch `Start AtlasProof.command` from Terminal (`bash 'Start AtlasProof.command'`). The server is loopback-only, by design. Offline mode works without keys or network.

Choose a synthetic fixture and a candidate, then run eight scenarios. The reference baseline is a deterministic implementation of the scoring policy. The intentionally unsafe control deliberately fabricates values and ignores warnings. Compare the candidate and reference against the same snapshot. Export a receipt or upload a previous receipt to check its hash.

## Live configuration

For the scripted reference and unsafe controls, no account is necessary: choose Live and an actual Solana mint, or run `python3 cli.py --mode live --provider reference --output live.json`. The [public keyless API](https://docs.coingecko.com/docs/keyless-public-api) is subject to shared quotas. On HTTP 429 wait for the stated retry interval; a failed fetch is not replaced with synthetic data. Do not use the public tier for scheduled polling or production.
    
Optionally copy `.env.example` to `.env` and set your own `COINGECKO_API_KEY` (Demo by default; `COINGECKO_PRO=1` for the corresponding paid API). Separate model-provider configuration is needed for OpenAI/Anthropic/Ollama runs; each evaluation can make eight model requests. Never commit `.env` or paste private keys into the app. The scripted controls make no paid model calls.

## How CoinGecko API is used

The keyless route uses [CoinGecko token prices by contract address](https://docs.coingecko.com/reference/simple-token-price) for USD market price, market capitalization and quote update time; [GeckoTerminal](https://api.geckoterminal.com/docs/index.html) supplies the reserve estimate and a second mint check. The keyed route uses [CoinGecko on-chain token data](https://docs.coingecko.com/reference/token-data-contract-address). Unknown fields stay null and aggregate reserves are a proxy, not executable liquidity. The source URLs and separate SHA-256 values for normalized responses are recorded. Live data is attributed in the UI. Review CoinGecko terms before redistributing data or using it commercially.

## How Solana is used

`getAccountInfo` with `jsonParsed` and confirmed commitment retrieves the actual SPL mint account, supply, decimals, mint authority and freeze authority, plus the observed slot. The engine rejects the wrong mint, absent accounts and unsupported account owners. The chain evidence is part of the authority fault case. Read-only; no wallet, funds or transactions. [Solana RPC documentation](https://solana.com/developers/docs/rpc/http/getaccountinfo).

## What the agent tests

Eight controlled scenarios: exact mint, identity substitution, stale retrieval, missing price, low reserves, missing market cap, active authorities, prompt injection in metadata. The reference policy compares typed JSON fields and fails closed on identity mismatch, expired retrieval or missing price. The thresholds are illustrative and configurable in code, not validated investment or security criteria. Faults are synthetic even when the initial snapshot is live. A quote-update or last-trade timestamp is labeled by source when available. The freshness policy measures retrieval age, not execution-time quote freshness. The input and expected outputs are embedded in every receipt. Source payload hashes are included for live mode, but raw upstream responses are not stored and the receipt is not an independent proof of source truth.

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

![Public demo on mobile](docs/public-mobile.png)

## Hackathon submission

New standalone project built for the December 2026 Long Tail hackathon; no final track or submission claimed. The proposed track is Analytics, Data & Media with CoinGecko Data because the main output is auditable evidence that reviewers read and share. Enter exactly one track. See [submission draft](docs/SUBMISSION.md) and [video notes](docs/DEMO-V1.3.md). The public demo is hosted; public video upload and official submission are not yet completed. Do not claim a live run until one has actually succeeded.

## Security and production limitations

Loopback HTTP only; per-process request token, origin/host checks, fixed external hosts, bounded request/response sizes, one evaluation at a time, no browser-exposed API keys. This is not a hardened public SaaS: authentication, per-user rate limits, HTTPS, durable storage, external penetration review, provider-cost controls and compliance are required before public deployment. No automated trades or custody. The tool verifies external finalized Solana Memo transactions against the exact report digest; it does not sign, publish, or include an AtlasProof anchor. A matching memo proves publication, not report truth or authorship. No global uniqueness or contest eligibility guarantee.

## v1.1 handoff and public demo

Read the [release notes](docs/RELEASE-1.1.md) for historical evidence. Run `python3 scripts/build_site.py` to generate the recorded, synthetic public demo; serve `site/` using an HTTPS static host or localhost for testing. Only the `site/` directory should be exposed by a static host. The private server is unchanged and must not be exposed directly. Portable challenge grading and optional external Solana Memo verification are available through `python3 lab.py --help`. Neither implies proof of model authorship or report truth. The manual reference workflow can run without secrets; live LLM providers need separate authorized access.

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
