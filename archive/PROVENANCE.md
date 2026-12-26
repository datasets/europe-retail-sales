# Provenance

`sts_trtu_m-retail.tsv.gz` (sha256 d0de79c0af4cb192da2c80444f240f49f63092fc5be8f0759ad92124767da7f7): first of two extracts from Eurostat's table "Turnover and volume of sales in wholesale and retail trade, monthly data" (sts_trtu_m, https://doi.org/10.2908/STS_TRTU_M), taken from its API on 27 December 2026 with User-Agent `DataHub (+https://datahub.io)`: volume of sales (VOL_SLS), adjusted for season and working days, 2021 = 100.

- `sts_trtu_m-retail.tsv.gz`: retail trade except of motor vehicles and motorcycles (G47).
- `sts_trtu_m-online.tsv.gz`: retail sale via mail-order houses or via internet (G4791).

They are snapshots; the scheduled job updates `data/` only.

Licence: Eurostat allows reuse, commercial or not, with credit (https://ec.europa.eu/eurostat/help/copyright-notice). This dataset is CC BY 4.0. Eurostat is not responsible for the result.

Changes made: the two joined into one row per country and month; averages of 12 months worked out; older make-ups of the euro area left out; Greece coded GR. No figure altered.
