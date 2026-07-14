---
name: quant-data-acquisition
description: "Plan and implement market-data acquisition for factor research. Use when Codex must choose or evaluate a data source, define a point-in-time universe, select price adjustment and frequency, design a raw OHLCV contract, record provenance, create an explicit synthetic fixture, or distinguish a provider/network failure from downstream research failures."
---

# Quant Data Acquisition

## Define the request

Specify the market, instruments, historical universe rule, start and end dates, bar frequency, timezone, currency, required fields, corporate-action treatment, and intended execution price. Resolve these choices before selecting a vendor or writing an adapter.

Inspect the target project for an existing provider, cache, symbol convention, trading calendar, and data root. Extend those interfaces when suitable instead of introducing a parallel data layer.

## Select the source

Choose a source that can supply the required history and point-in-time fields under acceptable licensing and revision policies. Record:

- provider and dataset identity;
- query parameters and retrieval time;
- raw symbol and canonical asset identifier;
- timezone, calendar, currency, and frequency;
- raw, adjusted, or total-return price convention;
- universe-membership method and known survivorship limitations.

Do not treat today's index constituents as historical membership. Include delisted instruments when the research claim requires them.

## Define the raw contract

Prefer an immutable long-form artifact with at least:

```text
date, code, open, high, low, close, volume
```

Keep `code` as a string. Add provider-specific fields rather than discarding them prematurely, and store provenance beside the data. Preserve the vendor response or a content hash when reproducibility matters.

## Handle failure honestly

- Fail explicitly when a provider, credential, endpoint, or requested field is unavailable.
- Do not silently replace failed real-data acquisition with synthetic rows.
- Use deterministic synthetic data only when the task explicitly needs a pipeline fixture; label every resulting artifact and conclusion as synthetic.
- Bound network requests by an explicit instrument set and date range unless the user authorizes a broader acquisition.

## Validate the handoff

Check that identifiers and timestamps parse, requested instruments and dates are represented, row counts are plausible, provenance is complete, and the adjustment convention matches the intended return calculation. Do not claim that OHLC consistency, duplicate resolution, or missingness has been cleaned here.

Hand the immutable raw artifact and its metadata to `quant-data-cleaning`.

## Avoid common errors

- Mixing adjusted and unadjusted price fields without documenting the return convention.
- Using publication data before its actual availability timestamp.
- Ignoring exchange calendars, timezones, currency changes, delistings, or symbol reuse.
- Confusing an empty successful response with a transport failure.
- Presenting synthetic-data performance as market evidence.
