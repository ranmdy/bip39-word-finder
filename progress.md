
# Seed Phrase Recovery — LUNC Wallet
**Target:** Find missing word from 23/24 BIP-39 words for a Terra Luna Classic wallet

---

## Known Words (23)
```
oblige sketch loud crime govern tennis ridge attack consider lava piece that
rocket total team obtain left cat magnet caught robust creek vacant
```

---

## Steps

### Step 1 — Set up the script file ✅
- [x] Create `recover_lunc.py` in this directory
- [x] Embed the full 2048-word BIP-39 English wordlist as a Python list
- [x] Define `KNOWN_WORDS` list from the 23 confirmed words above

### Step 2 — BIP-39 checksum validation (no network, pure math) ✅
- [x] Build a `word → index` lookup dict from the wordlist
- [x] For a 24-word candidate: convert each word to its 11-bit index
- [x] Concatenate all 264 bits → first 256 = entropy, last 8 = checksum
- [x] Compute `SHA256(entropy_bytes)[0]` and compare to the 8-bit checksum
- [x] Return True/False — this filters ~99.6% of candidates before any API call

### Step 3 — Address derivation (offline) ✅
- [x] For each checksum-valid combo, join words into a mnemonic string
- [x] Use `bip_utils`: generate seed → derive `m/44'/330'/0'/0/0`
- [x] Encode result as bech32 with prefix `terra`
- [x] Only the derived address ever leaves this machine — never the seed words

### Step 4 — Balance check (network) ✅
- [x] GET `https://lcd.terrarebels.net/cosmos/bank/v1beta1/balances/{address}`
- [x] Parse JSON response for any `uluna` or `uusd` balance > 0
- [x] Sleep 0.3s between calls to respect rate limits
- [x] On HTTP error or timeout: log the error, continue (don't crash)

### Step 5 — Output & progress display ✅
- [x] Print `Testing position X/24 ... Y/2048` with `\r` overwrite per word
- [x] On checksum pass: print the position + word immediately
- [x] On funded wallet: print `🎯 BALANCE FOUND` with full balance data
- [x] At end: print full summary table of all valid combos (position, word, address, balance flag)

### Step 6 — Test run
- [ ] Verify the 23 known words are all valid BIP-39 words
- [ ] Do a dry run with network calls disabled to confirm checksum logic works
- [ ] Run the full search

---

## Dependencies
```
pip install bip_utils requests
```

## Expected Output Volume
- ~49,152 combinations tested
- Statistically ~8–16 will pass checksum (1 in 256 chance per combo)
- At most a handful of API calls
- Runtime: < 2 minutes

---

## Status
- [x] Script written (`recover_lunc.py` → LUNC-specific)
- [x] Dependencies installed
- [x] Full search completed
- [x] Missing word identified → **`pill` at position 18**
- [x] Unified interactive script written → `recover.py`

## Files
| File | Purpose |
|---|---|
| `recover_lunc.py` | Original LUNC-only script |
| `recover_evm.py`  | EVM-only script (superseded) |
| `recover.py`      | **Unified tool** — asks phrase length, chain, words |
