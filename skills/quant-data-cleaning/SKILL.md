---
name: quant-data-cleaning
description: "Normalize and validate market data for cross-sectional factor research. Use when Codex must map raw OHLCV fields, standardize dates or asset codes, resolve duplicates, detect invalid prices and volume, measure coverage and cleaning losses, preserve economically meaningful missingness, or convert long observations into date-by-asset research matrices."
---

# Quant Data Cleaning

## Establish the input contract

Read the raw-data provenance before changing values. Confirm the market, calendar, timezone, frequency, asset-identifier rules, adjustment convention, and the meaning of missing or zero volume.

Preserve the immutable raw artifact. Implement cleaning through target-project modules when they already express these contracts.

## Normalize deterministically

- Map vendor fields to canonical names without losing the source mapping.
- Parse timestamps explicitly and sort by time and asset.
- Keep asset identifiers as strings and separate exchange or share-class identity when needed.
- Convert numeric fields with recorded coercion counts.
- Require one resolved observation per `(date, code)` key; investigate duplicate provenance before choosing a record.

For ordinary positive-price OHLCV bars, validate:

```text
low <= min(open, close) <= max(open, close) <= high
open, high, low, close > 0
volume >= 0
```

Adapt these checks when the instrument or vendor uses a different valid convention.

## Preserve missingness

Distinguish a non-trading day, suspension, ineligible asset, vendor gap, and parsing failure. Do not forward-fill OHLCV merely to make a dense matrix. Do not replace warm-up or unavailable observations with zero.

Do not winsorize prices during cleaning. Detect suspicious jumps and outliers, but resolve them using corporate-action and source evidence. Apply factor outlier treatment later and cross-sectionally.

## Audit every transformation

Report input and output row counts plus losses from invalid keys, numeric coercion, duplicate resolution, invalid OHLC, negative volume, and any task-specific filters. Measure coverage by date and asset, longest gaps, first and last valid observations, and universe attrition.

Fail or request a decision when losses are material or ambiguous; do not hide them behind a generic `dropna`.

## Build research outputs

Produce, as required by the target project:

- a cleaned long table with unique ordered keys;
- a date-by-asset price matrix with unique ordered axes and `NaN` for unknown values;
- point-in-time eligibility or tradability masks kept separate from prices;
- a machine-readable cleaning report and retained provenance.

Hand the price matrix, masks, calendar, and audit report to `quant-factor-testing`.

## Avoid common errors

- Letting numeric parsing strip leading zeros from identifiers.
- Keeping an arbitrary duplicate because it appears last in an unsorted file.
- Filling suspension or pre-listing gaps as if prices were observed.
- Mixing raw and adjusted prices across assets or dates.
- Filtering today’s surviving assets backward through history.
