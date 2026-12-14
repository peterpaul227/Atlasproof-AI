# Positioning and judging notes

Public examples reviewed (not an exhaustive catalog):
- [TailBack](https://www.youtube.com/watch?v=yDmX4PVxtLA): backtests on Solana pool data with devnet Memo hashes. Neither hashing nor Solana anchoring alone differentiates this entry.
- [TailWatch](https://www.youtube.com/watch?v=aMc3wtD9PtA) and [Launchpad Survival](https://chainlytics.dev/launchpad-survival): explain or track pool survival. AtlasProof evaluates an agent's behavior, not a pool's quality.
- [TailScout](https://github.com/CrypJoHub/tailscout) and [Long Tail Solana Agent](https://github.com/Shiizuku/long-tail-solana-agent): token research and monitoring outputs. AtlasProof is a test harness those agents could be evaluated against.

## Judge walkthrough
- Useful to a developer integrating an agent: show the first wrong-mint or stale-evidence failure, not just a score.
- CoinGecko market evidence matters because each scenario forces the candidate to retain or abstain on specific fields. A synthetic demo does not itself satisfy actual API use.
- Solana mint and freeze authorities inform expected behavior. Read-only data is sufficient for the Solana integration criterion; publication of a Memo is independent and optional.
- End to end: run the two controls, open a case, download and verify. Change a value while retaining the original receipt digest and observe rejection.
- Do not claim verified profitability, authentic publisher identity, a comprehensive security audit, or club-wide/market-wide exclusivity.
