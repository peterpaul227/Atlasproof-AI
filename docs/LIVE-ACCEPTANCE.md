# Live acceptance: keyless public CoinGecko and Solana

On 2026-12-14T15:36:22.610489+00:00 (UTC), AtlasProof ran a read-only evaluation against the Solana BONK mint `DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263`. The public CoinGecko API returned a USD quote; GeckoTerminal supplied aggregate reserves; Solana mainnet returned parsed SPL mint data at slot **481461509**. The first attempts encountered a shared HTTP 429; the successful test was run after the provider's retry interval.

- Provider under test: deterministic reference policy, **not an LLM**.
- Result: 8/8 scripted checks; zero provider-response errors.
- Receipt locally verified: `2e70111c733afc6037588ee21f077abc09875bf64e448925a5eb75d16bb31326`. This records the hash observed in the test, not a signature, public receipt, or on-chain commitment.
- Evidence provenance: [CoinGecko Keyless Public API](https://docs.coingecko.com/docs/keyless-public-api), [GeckoTerminal](https://www.geckoterminal.com/dex-api), [Solana RPC](https://solana.com/developers/docs/rpc/http/getaccountinfo).
- Report uses a real fetched snapshot; all adverse scenario edits are controlled and synthetic. No API credentials, crypto trades, transaction signing, costs, or OpenAI/Claude inference were involved.

Reproduce the example locally with an internet connection:

```sh
python3 cli.py --mode live --provider reference --mint DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263 --output live.json
python3 cli.py --verify live.json
```

Actual values, retrieval time, slot and receipt hash change between runs. Shared free-tier rate limits can temporarily prevent retrieval. The public web demo deliberately retains a fixed synthetic dataset, so its examples remain reproducible and no external API quota is needed.
