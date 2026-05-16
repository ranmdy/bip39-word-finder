# bip39-word-finder

recovers the single missing word from an otherwise complete BIP-39 mnemonic.

works on 12, 15, 18, 21, and 24-word phrases with one word missing. tries
every possible word at every possible position, filters by checksum locally,
then only hits the network for candidates that actually pass.

**supported chains:** Terra Classic (LUNC), Cosmos Hub (ATOM), Osmosis (OSMO),
Ethereum, Polygon, Arbitrum, Optimism, Base, BNB Smart Chain, Avalanche C-Chain.

---

## how it works

BIP-39 bakes a checksum into the last word of every seed phrase. for a 24-word
phrase, the last 8 bits of the 264-bit word sequence have to match the first
byte of `SHA256(entropy)`. that kills ~255 out of every 256 candidates before
any network call happens.

the loop:

1. **enumerate** — for each of the N positions, try all 2,048 BIP-39 words
2. **checksum gate** — recompute the BIP-39 checksum in pure Python. anything
   that doesn't pass gets dropped. for a 24-word phrase, about 8–16 survive
   out of 49,152 total candidates
3. **derive** — for the survivors, derive the wallet address offline using
   standard BIP-44 paths. the words never leave the machine
4. **balance check** — query the chain's public REST/RPC for each derived
   address. EVM chains are checked in parallel via `ThreadPoolExecutor`

---

## files

| file | what it does |
|------|-------------|
| `recover.py` | the main tool — interactive, prompts for everything |
| `recover_lunc.py` | original LUNC-only script with hardcoded words, kept for reference |
| `recover_evm.py` | EVM-only version with hardcoded words, superseded by `recover.py` |

use `recover.py`.

---

## setup

```bash
pip install bip_utils requests
```

Python 3.10+.

---

## usage

```bash
python recover.py
```

it'll ask for:
- phrase length (12/15/18/21/24)
- which chain(s) to check — single chain, "All EVM", or "Everything"
- your known words in order, space-separated

then it works through every position, prints each checksum-valid combo with its
derived address and balance, and gives a summary table at the end:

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

## privacy

the seed phrase is never written to disk or sent over the network. only the
derived wallet address goes out in API calls. if you're not comfortable running
it on a networked machine, you can disable balance checks and run the checksum
loop air-gapped — the checksum filter alone usually narrows it down to a handful
of candidates you can check manually.

---

## a few other things

- the BIP-39 wordlist is embedded directly in each script, no external file needed
- EVM chains all derive to the same address (`m/44'/60'/0'/0/0`), so they're
  done in one pass
- Cosmos chains with a different bech32 prefix (e.g. Osmosis uses `osmo`) get
  re-encoded from the same public key hash
