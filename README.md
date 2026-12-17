# ChromaPact

[Open the lab](https://xiaoyu7799.github.io/chromapact-genlayer/) · [Issued receipt](https://xiaoyu7799.github.io/chromapact-genlayer/?receipt=1) · [Held receipt](https://xiaoyu7799.github.io/chromapact-genlayer/?receipt=2) · [Studionet contract](https://explorer-studio.genlayer.com/address/0x6e36715E9A3402Ea0f8b93D018Ec203D14f3D96f)

Designers and integrators can agree on a foreground, surface and minimum contrast without trusting a screenshot of one theme. The contract produces a two-mode CSS variable pair only when both modes pass. Anyone can retire an outdated receipt by proving its upstream colors changed.

## Use a pair

1. Connect a signer and choose Primer tokens plus a normal-text contrast floor. The initial sample is a cached preview.
2. Check both modes. Validators independently fetch [light](https://cdn.jsdelivr.net/npm/@primer/primitives@latest/dist/json/colors/light.json) and [dark](https://cdn.jsdelivr.net/npm/@primer/primitives@latest/dist/json/colors/dark.json) from the latest Primer primitives distribution via jsDelivr. They compare canonical hex values and ratios. Clients cannot supply their own palette.
3. Share the resulting URL. HELD identifies a failed mode. Change tokens and issue a fresh receipt. ISSUED unlocks CSS export from the contract. Load the resulting file and use `color:var(--ink)` with `background:var(--paper)`.
4. Run Recheck drift before each release. Any change to either pair makes that record STALE permanently. Reissue to adopt new values. An old download cannot be revoked.

## What the check means

[ChromaPact](contracts/chromapact.py) uses opaque sRGB, a linearization table rounded to 1e-9 and integer relative luminance weights 2126/7152/722. Contrast is floored to units of 0.0001 before comparing to 45000 or 70000. This checks a color pair only. It cannot certify an entire site, enforce deployed styles, detect overlays or guarantee CDN freshness. Network errors or malformed data do not issue a receipt. Rechecks are manual. Cached endpoints can disagree. Consensus checks observations of a shared source, not its independence.

## Recorded example

Chromium on a local production build signed three calls with an ephemeral SDK wallet:

- `issue("fg.default","canvas.default",45000)` → #1 ISSUED, 15.7976 and 16.0160. `recheck("1")` kept it active. `css("1")` returned light and dark variables.
- `issue("fg.onEmphasis","canvas.default",45000)` → #2 HELD. Light was white on white (1:1), despite dark passing.
- A separate SDK signer attempted `recheck("2")`. The expected NOT_ACTIVE execution error left #2 held. Token drift is tested offline with changed fixtures.

![Desktop lab](evidence/1440.png)

## Run and verify

Node 24, npm, Python 3.12 and genvm-lint 0.11.0 with the runner declared on line one of the contract. Use Stable Studionet only (61999, https://studio.genlayer.com/api).

```sh
npm ci
npm test
npm run build
npm run dev
npm run lint
npm run verify
```

The Python tests use local fixtures. Lint retrieves the deployed bytes and checks equality before running the official linter. Verify is read-only and checks the source, finality, majority votes, expected rejection and latest-final state. For a historical snapshot see [receipts and readback](evidence/verification.json), [case hashes](evidence/cases.json), [deployment](deployment.json), [lint](evidence/lint-deployed.json) and [mobile view](evidence/390.png). Append a receipt hash to https://explorer-studio.genlayer.com/tx/ to inspect it.

Use an injected wallet with test GEN or a temporary browser signer funded by the Studionet faucet. Temporary keys are held in memory only. The pending transaction hash and arguments stay in local storage for resumption. Wait for finality and readback before acting again. Never use real funds.

For an independent deployment use a separate working copy without deployment.json or the existing evidence directory. Run `npm run deploy` and rebuild. The deployment script resumes from evidence/deploy.json, stores temporary keys under ignored artifacts until success and never rewrites an existing completed deployment. Historical cases and links belong to the original instance.
