# PR-7 manual fee-provenance procedure (OA-02-3)

**Activation: NONE.** Use this when the probe records `fees.status = "unavailable"` (Alpaca's docs host refuses programmatic access). It satisfies the **evidence half** of PR-7. A person must still read and record the Tier 1 taker value (OA-02 §0a).

**Rules:**
- Use an **ordinary browser session.** No scripts, no changed browser identity, no proxies or alternate hosts (OA-02-4).
- **Do not commit the page itself.** Commit only the record.

## Steps (Windows)

1. **Open** `https://docs.alpaca.markets/docs/crypto-fees` in your normal browser. Note the browser name and version.
2. **Record the time.** In PowerShell: `(Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ')`.
3. **Save the evidence** to a new folder **outside** any git clone, for example `$HOME\CSL001-Fee-Provenance\fp-01\`:
   - the page as HTML (`Ctrl+S`, "Webpage, HTML only") as `crypto-fees.html`;
   - a PDF (`Ctrl+P` → "Save as PDF") as `crypto-fees.pdf`;
   - a screenshot of the fee tier table as `crypto-fees-table.png`.
4. **Hash each file:**
   ```powershell
   Get-ChildItem $HOME\CSL001-Fee-Provenance\fp-01 | Get-FileHash -Algorithm SHA256 | Format-List Path, Hash
   ```
5. **Read the table.** Write down the **Tier 1** maker and taker rates exactly as displayed, with their volume band. **Also record any statement of the currency fees are charged in**, especially whether a BTC/USD **buy** fee is taken in BTC. It bears on FD18 item 2 (exit quantity and dust). If the page does not say, record "not stated".
6. **Second copy.** Copy the folder to your second custody location within 24 h.
7. **Commit the record** `evidence/CSL001_FEE_PROVENANCE_01.md` containing:
   - URL, retrieval UTC, browser and version;
   - the SHA-256 of each saved file;
   - Tier 1 maker and taker as displayed, with the volume band;
   - the founder's statement that the values were read from the page;
   - both custody locations, by name only, never their contents.
8. **Second reading (recommended).** Upload the screenshot to GPT or Claude so a second reader can confirm the Tier 1 values. Note the confirmation in the record.

## Effect

| Result | Consequence |
|---|---|
| Record complete and Tier 1 taker read | PR-7 **PASS** |
| Taker ≠ 25 bps | Update v0.2 §5.6 and c_rt through a recorded revision. **No feasibility threshold changes** |
| Record missing | PR-7 **UNVERIFIED**, and the FD03 decision is blocked (rev 5 §6, rule 3) |
