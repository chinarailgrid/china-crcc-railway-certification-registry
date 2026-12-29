# China CRCC Railway Product Certification Registry (Bilingual Open Dataset)

[![DOI](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.25729680-007ec6.svg)](https://doi.org/10.5281/zenodo.25729680) [![License: CC BY 4.0](https://img.shields.io/badge/License-CC_BY_4.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/) [![Snapshot: 2026-12-28](https://img.shields.io/badge/Snapshot-2026--12--28-0B1B33.svg)](docs/data-cleaning-log.md)

Open, machine-readable bilingual (Chinese/English) dataset of **5,190 active CRCC railway product certificates** issued under China Railway Test & Certification Center (CRCC) schemes, structured for railway EPC procurement teams, rolling-stock and electrification engineers, standards researchers, and industrial supply-chain analysts.

Maintained by **[ChinaRailGrid](https://www.chinarailgrid.com/)** (`华轨电`) | Part of **[isot.si](https://isot.si/)**: websites, engineering tools, and verified corpora.

- **Sister Open Dataset**: [China Railway & Power Equipment Standards Crosswalk](https://github.com/chinarailgrid/china-railway-power-standards-crosswalk) ([Zenodo DOI: `10.5281/zenodo.25724361`](https://doi.org/10.5281/zenodo.25724361))
- **Live Certificate Lookup Tool**: [https://www.chinarailgrid.com/crcc-verify](https://www.chinarailgrid.com/crcc-verify)

## Registry Snapshot Summary (`2026-12-28`)

| Metric | Verified Value | Notes |
|---|---:|---|
| Active (`valid`) CRCC certificates | **5,190** | Snapshot UTC `2026-12-28T02:30:01Z`; `cert_no` 100% unique |
| Historical (`missing_from_latest`) certs excluded | **229** | Excluded from active CSV/JSON tables (total tracked ledger: `5,419`) |
| Certified manufacturers (`company_name_zh` / `_en`) | **1,208** | `1,207` linked to live ChinaRailGrid factory profiles (`5,188` certs); `707` hold multiple certs |
| Official CRCC product categories | **30** | `30` verbatim designations across `21` two-digit numeric codes (`03` to `57`, including `8` dual-wording pairs) plus `1` notice category (`22.04.5301`) |
| Named CRCC certification rules | **288** | 100% English-translated; covers `5,188` certs (`2` notice-only certs omit rule titles upstream) |
| Normalized technical standards cited | **531** | Across `15` prefixes (`TB/T`, `Q/CR`, `TJ/CL`, `T/CAMET`, `GB/T`, etc.); `47` matched to `18` ChinaRailGrid hubs |
| Certificate issue date span | `2021-12-29` to `2026-12-23` | 100% ISO-8601 (`YYYY-MM-DD`) |
| Certificate expiry (`valid_until`) span | `2026-12-28` to `2031-12-22` | 100% ISO-8601 (`YYYY-MM-DD`) |

## What This Repository Contains

Every table is published in both RFC-4180 UTF-8 CSV and JSON with identical records and programmatic parity verification.

| Dataset File | Format | Records | Columns | Description |
|---|---|---:|---:|---|
| [`data/crcc_certificates_active.csv`](data/crcc_certificates_active.csv) ([JSON](data/crcc_certificates_active.json)) | CSV / JSON | **5,190** | 17 | All active CRCC certificates with bilingual categories, bilingual rules, normalized standards, holder/manufacturer/factory entities, scrubbed model summaries, validity dates, and canonical URLs |
| [`data/crcc_certification_rules.csv`](data/crcc_certification_rules.csv) ([JSON](data/crcc_certification_rules.json)) | CSV / JSON | **288** | 9 | Every named CRCC certification rule with engineer-grade English translation, primary category, cited standards, active certificate count, and certified manufacturer count |
| [`data/crcc_categories_summary.csv`](data/crcc_categories_summary.csv) ([JSON](data/crcc_categories_summary.json)) | CSV / JSON | **30** | 7 | All 30 CRCC product category designations (`03` through `57` plus notice rule `22.04.5301`) with rule counts, certificate counts, manufacturer counts, and top 5 cited standards |
| [`data/crcc_standards_index.csv`](data/crcc_standards_index.csv) ([JSON](data/crcc_standards_index.json)) | CSV / JSON | **531** | 8 | Deduplicated, ASCII-normalized index of every technical standard cited by active CRCC certificates (`TB/T`, `Q/CR`, `TJ/*`, `T/CAMET`, `GB/T`, etc.) with live ChinaRailGrid hub links |
| [`data/crcc_certified_manufacturers.csv`](data/crcc_certified_manufacturers.csv) ([JSON](data/crcc_certified_manufacturers.json)) | CSV / JSON | **1,208** | 10 | Deduplicated certified corporate holders with active certificate counts, category/rule breadth, top cited standards, earliest/latest expiry window, and canonical ChinaRailGrid factory URLs |

### Documentation & Tooling

- [Schema & Normalization Methodology](docs/schema-and-methodology.md): Field-by-field data dictionary, standard-code normalization rules, model-summary truncation policy, and relational join keys
- [CRCC Certification & EPC Procurement Verification Guide](docs/crcc-certification-guide.md): How CRCC product categories, multi-plant OEM structures (`company_name_zh` vs. `manufacturer_zh` vs. `factory_zh`), and standard editions work in railway tenders
- [Data Cleaning & Audit Log](docs/data-cleaning-log.md): Reproducible cleaning steps, upstream CRCC registry quirks (dual category wording, punctuation variants, notice-only records), and privacy hygiene guarantees
- [`scripts/validate_dataset.py`](scripts/validate_dataset.py): Zero-dependency Python validator verifying row counts, unique primary keys, ISO dates, zero residual CJK in English columns, zero PII/secrets, CSV/JSON parity, and README number consistency
- [`scripts/sync_mirrors.py`](scripts/sync_mirrors.py): Zero-secret mirror sync script for Hugging Face Datasets (5 YAML-configured CSV subsets) and Kaggle Public Datasets

## Top 10 CRCC Product Categories by Active Certificates

| Code | Category (English) | Category (Chinese) | Rules | Active Certs | Manufacturers |
|---|---|---|---:|---:|---:|
| `13` | Railway Track Components and Fittings | `13铁路线上构件、配件` | 38 | **1,930** | 566 |
| `15` | Railway Traction Power Supply Equipment and Fittings | `15铁道牵引供电设备、器材` | 23 | **1,007** | 179 |
| `11` | Railway Signaling Equipment | `11铁路信号设备` | 50 | **666** | 137 |
| `06` | Railway Vehicle Components | `06铁路车辆零部件` | 55 | **462** | 162 |
| `09` | EMU Components | `09动车组零部件` | 13 | **339** | 66 |
| `03` | Railway Locomotive Components | `03铁路机车零部件` | 16 | **182** | 71 |
| `12` | Railway Communication Equipment | `12铁路通信设备` | 16 | **136** | 49 |
| `53` | Urban Rail Track Works Products | `53城轨工务产品` | 9 | **91** | 50 |
| `14` | Railway Track Maintenance Tools and Equipment | `14铁路线路养护机具` | 4 | **68** | 18 |
| `52` | Urban Rail Traction Power Supply Products | `52城轨牵引供电产品` | 6 | **57** | 16 |

## Most Cited Technical Standards in Active CRCC Certificates

| Standard Code | Prefix | Active Certs | Manufacturers | Rules | ChinaRailGrid Hub |
|---|---|---:|---:|---:|---|
| `TB/T 3065-2020` | `TB/T` | 165 | 71 | 6 | [Hub](https://www.chinarailgrid.com/standards/tb-t-3065) |
| `TB/T 1495-2020` | `TB/T` | 153 | 65 | 6 | [Hub](https://www.chinarailgrid.com/standards/tb-t-1495) |
| `Q/CR 562.2-2017` | `Q/CR` | 131 | 21 | 1 | [Hub](https://www.chinarailgrid.com/standards/q-cr-562) |
| `Q/CR 562.2-2017/XG-2018` | `Q/CR` | 125 | 20 | 1 | [Hub](https://www.chinarailgrid.com/standards/q-cr-562) |
| `Q/CR 749.3-2020` | `Q/CR` | 116 | 47 | 2 | Registry index |
| `Q/CR 564-2017` | `Q/CR` | 111 | 55 | 2 | Registry index |
| `Q/CR 564-2017/XG1-2024` | `Q/CR` | 111 | 55 | 2 | Registry index |
| `Q/CR 563-2017` | `Q/CR` | 108 | 51 | 2 | Registry index |
| `Q/CR 563-2017/XG1-2024` | `Q/CR` | 108 | 51 | 2 | Registry index |
| `TB/T 412-2020` | `TB/T` | 89 | 18 | 2 | [Hub](https://www.chinarailgrid.com/standards/tb-t-412) |

Overall prefix distribution across the **531** unique cited standards: `TB/T` (203), `Q/CR` (156), `TJ/CL` (54), `T/CAMET` (29), `TJ/DW` (24), `GB/T` (22), `TJ/JW` (18), `TJ/GW` (6), `TJ/GD` (4), `CRCC/T` (4), `CZJS/T` (4), `CJ/T` (3), `TJ/CW` (2), `T/CCTAS` (1), and `T/CNESA` (1). Across the active ledger, `3,832` certificates list one or more normalized technical standards, while `1,358` certificates omit a standard string in the public CRCC summary record.

## Quickstart (Python / Pandas)

```python
import pandas as pd

certs = pd.read_csv("data/crcc_certificates_active.csv")
rules = pd.read_csv("data/crcc_certification_rules.csv")
stds = pd.read_csv("data/crcc_standards_index.csv")
mfgs = pd.read_csv("data/crcc_certified_manufacturers.csv")

# Example 1: Find all CRCC-certified manufacturers for OCS fittings (TB/T 2075)
ocs = certs[certs["standards_referenced"].fillna("").str.contains("TB/T 2075")]
print(ocs[["cert_no", "company_name_en", "rule_name_en", "valid_until"]].head(10))

# Example 2: Flag multi-plant or OEM-subsidiary certificates (factory != certificate holder)
multi_plant = certs[
    certs["factory_zh"].fillna("").ne("")
    & (certs["factory_zh"] != certs["company_name_zh"])
]
print(f"Certificates where manufacturing plant differs from holder: {len(multi_plant)}")
```

Run the built-in zero-dependency integrity suite after any local modification:

```bash
python scripts/validate_dataset.py
```

## Public-Registry Provenance & Non-Affiliation Notice

1. **Independent Open-Data Publisher**: This dataset is compiled, translated, and normalized by [ChinaRailGrid](https://www.chinarailgrid.com/) from publicly announced CRCC railway product certification registry records (`2026-12-28` snapshot). ChinaRailGrid is **not affiliated with, sponsored by, or endorsed by** China Railway Test & Certification Center Co., Ltd. (CRCC) or China State Railway Group Co., Ltd.
2. **Verification Required Before Contract Award**: Certification status can change at any time due to surveillance audits, suspensions, revocations, scope revisions, or renewals. Before issuing a purchase order or qualifying a bidder, always verify live certificate status, full model-schedule annexes, and factory production scope directly against the official CRCC portal or [https://www.chinarailgrid.com/crcc-verify](https://www.chinarailgrid.com/crcc-verify).
3. **Zero PII & Public Corporate Records Only**: This repository contains strictly public corporate certification metadata (certificate numbers, product rules, standards cited, legal entity names, and scrubbed model codes). It intentionally excludes personal names, phone numbers, emails, street addresses, Unified Social Credit Codes, internal database IDs, and private supplier contact details.
4. **Third-Party Standards Copyright**: Technical standard identifiers (`TB/T`, `GB/T`, `Q/CR`, `TJ/*`, `T/CAMET`) appear strictly as bibliographic citation keys. Full normative texts remain the copyright of their respective issuing bodies.

## Live Tools & Ecosystem

- **Public CRCC Certificate Lookup**: [https://www.chinarailgrid.com/crcc-verify](https://www.chinarailgrid.com/crcc-verify)
- **Live Technical Standards Engine**: [https://www.chinarailgrid.com/standards](https://www.chinarailgrid.com/standards)
- **Audited Chinese OEM Directory**: [https://www.chinarailgrid.com/suppliers](https://www.chinarailgrid.com/suppliers)
- **Verification Methodology**: [https://www.chinarailgrid.com/verification](https://www.chinarailgrid.com/verification)
- **Sister Open Dataset (Standards Crosswalk)**: [https://github.com/chinarailgrid/china-railway-power-standards-crosswalk](https://github.com/chinarailgrid/china-railway-power-standards-crosswalk) ([DOI `10.5281/zenodo.25724361`](https://doi.org/10.5281/zenodo.25724361))
- **Parent Engineering & Verified-Corpora Hub**: [https://isot.si/](https://isot.si/) (websites, engineering tools, and verified corpora)

## Citation & License

Licensed under [CC-BY-4.0](LICENSE). Machine-readable citation metadata is provided in [`CITATION.cff`](CITATION.cff) (supported by GitHub's "Cite this repository" BibTeX/APA generator).

---

Maintained by [ChinaRailGrid](https://www.chinarailgrid.com/) | Part of [isot.si](https://isot.si/) (websites, engineering tools, and verified corpora).
