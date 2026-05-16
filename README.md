# bip39-word-finder

Recovers the single missing word from an otherwise complete BIP-39 mnemonic. Tests every possible position and every possible word, filters by checksum locally, then derives addresses and checks on-chain balances only for the candidates that pass.

Supports phrase lengths: **12 / 15 / 18 / 21 / 24 words**, one missing.

Supported chains: Terra Classic (LUNC), Cosmos Hub (ATOM), Osmosis (OSMO), Ethereum, Polygon, Arbitrum, Optimism, Base, BNB Smart Chain, Avalanche C-Chain.

---

## How it works

BIP-39 bakes a checksum into the last word of every seed phrase. For a 24-word phrase, the last 8 bits of the 264-bit word sequence must match the first byte of `SHA256(entropy)`. That constraint eliminates ~255 out of every 256 candidates before any network call happens.

The search loop:

1. **Enumerate** — for each of the N positions, try all 2,048 BIP-39 English words.
2. **Checksum gate** — recompute the BIP-39 checksum in pure Python. Reject anything that doesn't pass. Roughly 8–16 candidates survive out of 49,152 for a 24-word phrase.
3. **Address derivation** — for survivors only, derive the wallet address offline using standard BIP-44 paths (`m/44'/coin'/0'/0/0`). The seed words never leave the machine.
4. **Balance check** — query the chain's public REST/RPC endpoint for each derived address. EVM chains are queried in parallel using `ThreadPoolExecutor`.

---

## Files

| File | Purpose |
|------|---------|
| `recover.py` | **Main tool.** Interactive — prompts for phrase length, chain(s), and known words. |
| `recover_lunc.py` | Original LUNC-only script with hardcoded known words. Kept for reference. |
| `recover_evm.py` | EVM-only script with hardcoded known words. Superseded by `recover.py`. |

`recover.py` is the one you want.

---

## Setup

```bash
pip install bip_utils requests
```

Python 3.10+ (uses the `list[str]` annotation syntax).

---

## Usage

```bash
python recover.py
```

You'll be prompted for:

- **Phrase length** — how many words the full phrase should have (12/15/18/21/24)
- **Chain(s)** — select one or more by number; "All EVM" and "Everything" shortcuts are available
- **Known words** — the N-1 words you have, space-separated, in order

The tool inserts the missing word at every position and prints each checksum-valid combination with its derived address(es) and balance. At the end it prints a full summary table.

```
╔══════════════════════════════════════════════════════════╗
║         BIP-39 Seed Phrase Recovery Tool                 ║
║  Checksum validation is local — only addresses hit APIs  ║
╚══════════════════════════════════════════════════════════╝

How many words in the full phrase? [12/15/18/21/24]: 24
...
Position  1/24...
  ✓ Checksum PASS  pos= 7  word='example'
    EVM                 : 0xAbCd...
    Terra Classic (LUNC): terra1...
    Balance: empty on all selected chains
```

---

## Privacy

The seed phrase is never serialized to disk or sent over the network. Only the derived wallet address is used in API calls. If you're still uncomfortable running this on a networked machine, disable balance checks and run the checksum loop air-gapped — the checksum filter alone is usually enough to narrow it down to a handful of candidates you can check manually.

---

## Notes

- The BIP-39 English wordlist is embedded directly in each script — no external file dependency.
- EVM chains all share the same derived address (`m/44'/60'/0'/0/0`), so they're checked in one derivation pass.
- Cosmos chains that use a different bech32 prefix than `cosmos` (e.g. Osmosis's `osmo`) re-encode the public key hash using the correct prefix.
- Rate limiting: a short sleep between API calls is built in for the single-chain scripts. The unified `recover.py` uses parallel requests instead.
