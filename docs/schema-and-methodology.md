# Schema & Normalization Methodology

This document defines the exact relational schema, bilingual translation standards, technical-standard normalization grammar, and URL conventions for the **China CRCC Railway Product Certification Registry** dataset (`2026-12-28` snapshot).

## 1. File Inventory & Relational Keys

All five tables are published in both UTF-8 RFC-4180 CSV (`\n` line endings) and indented UTF-8 JSON with verified 1:1 row and value parity.

| Table | Primary Key | Rows | Join Keys |
|---|---|---:|---|
| `crcc_certificates_active` | `cert_no` | 5,190 | `category_zh`, `rule_name_zh`, `company_name_zh`, split(`standards_referenced`, `"; "`) |
| `crcc_certification_rules` | `rule_name_zh` | 288 | `category_zh`, split(`standards_cited`, `"; "`) |
| `crcc_categories_summary` | `category_zh` | 30 | `category_code`, split(`top_standards`, `"; "`) |
| `crcc_standards_index` | `standard_code` | 531 | `base_code` (crosswalk key into [China Railway & Power Standards Crosswalk](https://github.com/chinarailgrid/china-railway-power-standards-crosswalk)) |
| `crcc_certified_manufacturers` | `company_name_zh` | 1,208 | `company_name_en`, `chinarailgrid_supplier_url` |

## 2. Field-by-Field Data Dictionary

### 2.1 `data/crcc_certificates_active.csv` (5,190 rows, 17 columns)

| Column | Type | Nullable | Description |
|---|---|---|---|
| `cert_no` | string | No | Unique official CRCC certificate identifier (e.g., `CRCC10224P11637R5M-013`) |
| `registry_status` | string | No | Always `valid` in this active-registry table (`229` historical `missing_from_latest` rows are excluded) |
| `category_code` | string | No | Two-digit CRCC product category code (`03` to `57`) or `UNSPECIFIED` for the 2 notice-only records under Rule `22.04.5301` |
| `category_zh` | string | No | Official Chinese CRCC category designation verbatim from registry |
| `category_en` | string | No | Verified English railway-engineering translation (0 residual CJK characters) |
| `rule_name_zh` | string | Yes | Official Chinese CRCC implementation rule name (`2` notice-only records are empty) |
| `rule_name_en` | string | Yes | Verified English railway-engineering translation (`100%` coverage of all `288` named rules) |
| `standards_referenced` | string | Yes | Semicolon-delimited (`"; "`) ASCII-normalized technical standard codes cited on the certificate (`3,832` populated; `1,358` empty upstream) |
| `company_name_zh` | string | No | Legal Chinese corporate name of the CRCC certificate holder (applicant / 委托人) |
| `company_name_en` | string | No | Verified English corporate name of the certificate holder (pure ASCII, 1:1 bijective with `company_name_zh`) |
| `manufacturer_zh` | string | Yes | Official Chinese name of the listed manufacturer (生产者) when published separately (`144` rows differ from `company_name_zh`) |
| `factory_zh` | string | Yes | Official Chinese name of the listed production plant (生产企业) when published separately (`229` rows differ from `company_name_zh`) |
| `models_summary` | string | Yes | Scrubbed model/specification summary capped cleanly at `<= 500` characters at semicolon item boundaries |
| `issue_date` | date | No | Certificate issue/reissue date in ISO-8601 format (`YYYY-MM-DD`, range `2021-12-29` to `2026-12-23`) |
| `valid_until` | date | No | Certificate expiration date in ISO-8601 format (`YYYY-MM-DD`, range `2026-12-28` to `2031-12-22`) |
| `chinarailgrid_supplier_url` | URL | Yes | Canonical ChinaRailGrid supplier profile URL (`https://www.chinarailgrid.com/suppliers/<slug>`) ONLY for published profiles (`5,188` certs; empty string for `2` unlinked certs) |
| `chinarailgrid_verify_url` | URL | No | Canonical public lookup portal (`https://www.chinarailgrid.com/crcc-verify`) |

### 2.2 `data/crcc_certification_rules.csv` (288 rows, 9 columns)

| Column | Type | Description |
|---|---|---|
| `rule_name_zh` | string | Unique non-empty CRCC certification rule name |
| `rule_name_en` | string | Verified English railway-engineering translation |
| `category_code` | string | Unique two-digit CRCC category code (`0` rules span multiple codes) |
| `category_zh` | string | Primary (modal) Chinese category designation for this rule |
| `category_en` | string | Verified English translation of `category_zh` |
| `standards_cited` | string | All normalized standard codes cited across active certificates under this rule, sorted by citation frequency |
| `active_cert_count` | integer | Active certificate count under this rule (sums to `5,188`; `2` active certs carry no upstream rule title) |
| `certified_manufacturer_count` | integer | Distinct certified corporate holders (`company_name_zh`) under this rule |
| `chinarailgrid_verify_url` | URL | Canonical lookup URL (`https://www.chinarailgrid.com/crcc-verify`) |

### 2.3 `data/crcc_categories_summary.csv` (30 rows, 7 columns)

| Column | Type | Description |
|---|---|---|
| `category_code` | string | Two-digit CRCC code (`03` to `57`) or `UNSPECIFIED` |
| `category_zh` | string | Official Chinese category designation (primary key) |
| `category_en` | string | Verified English category name |
| `rule_count` | integer | Distinct named certification rules observed under this category designation |
| `active_cert_count` | integer | Active certificates in this category (sums to `5,190`) |
| `certified_manufacturer_count` | integer | Distinct certified corporate holders in this category |
| `top_standards` | string | Up to 5 most frequently cited normalized standard codes in this category |

### 2.4 `data/crcc_standards_index.csv` (531 rows, 8 columns)

| Column | Type | Description |
|---|---|---|
| `standard_code` | string | Normalized ASCII technical standard edition code (e.g., `TB/T 2075.1-2024`, `Q/CR 562.2-2017/XG-2018`) |
| `base_code` | string | Edition-independent base standard code (e.g., `TB/T 2075.1`, `Q/CR 562.2`) |
| `std_type` | string | Issuing body prefix (`TB/T`, `Q/CR`, `TJ/CL`, `T/CAMET`, `TJ/DW`, `GB/T`, `TJ/JW`, `TJ/GW`, `TJ/GD`, `CRCC/T`, `CZJS/T`, `CJ/T`, `TJ/CW`, `T/CCTAS`, `T/CNESA`) |
| `active_cert_count` | integer | Number of active CRCC certificates citing this standard edition |
| `certified_manufacturer_count` | integer | Distinct certified corporate holders with at least one active cert citing this standard |
| `rule_count` | integer | Distinct certification rules citing this standard |
| `sample_categories_en` | string | Up to 3 top English product categories citing this standard |
| `chinarailgrid_hub_url` | URL | Dedicated ChinaRailGrid bilingual standard hub URL when matched (`47` standards matched to `18` live hubs; empty string otherwise) |

### 2.5 `data/crcc_certified_manufacturers.csv` (1,208 rows, 10 columns)

| Column | Type | Description |
|---|---|---|
| `company_name_zh` | string | Unique legal Chinese corporate name of the certified holder |
| `company_name_en` | string | Verified ASCII English corporate name |
| `active_cert_count` | integer | Active CRCC certificates held (sums to `5,190`) |
| `category_count` | integer | Number of distinct `category_en` designations held (matches item count of `categories_en`) |
| `rule_count` | integer | Number of distinct named certification rules held |
| `categories_en` | string | Semicolon-delimited list of all `category_en` designations held, ordered by cert count |
| `top_standards` | string | Up to 5 most frequently cited normalized standard codes across this holder's active certificates |
| `earliest_valid_until` | date | Earliest expiry date among this holder's active certificates (`YYYY-MM-DD`) |
| `latest_valid_until` | date | Latest expiry date among this holder's active certificates (`YYYY-MM-DD`) |
| `chinarailgrid_supplier_url` | URL | Published ChinaRailGrid factory profile URL (`1,207` linked; `1` unlinked manufacturer has empty string) |

## 3. Standard-Code Normalization Rules

Raw CRCC registry `standard` fields mix full-width semicolons (`；`), Chinese em-dashes (`U+2014`), inconsistent prefix spacing (`GB /T`, `Q/CR749.3`, `CRCC/T(GW)002`), amendment text (`和第1号修改单`), appendix suffixes (`附录C`), and parenthetical clause exclusions (`（不含5.3a)及5.5条款）`). Normalization applies the following deterministic pipeline:

1. Split on `;` and `；`.
2. Strip parenthetical Chinese clause exclusions/scope notes starting at the first `(` or `（` containing CJK characters, while preserving pure-ASCII designators such as `CRCC/T(DW)` and `CRCC/T(GW)`.
3. Strip trailing Chinese amendment notes (`和第...号修改单`) and appendix tags (`附录[A-Z]`).
4. Replace Unicode dash variants (`U+2014`, `U+2013`, `U+FF0D`, `U+2015`) with ASCII `-`.
5. Normalize prefix spacing (`GB/T `, `TB/T `, `Q/CR `, `CRCC/T(DW) `, `CRCC/T(GW) `, `CRCC/T `).
6. Standardize China Railway (`Q/CR`) amendment suffixes to `/XG`-delimited form (e.g., `Q/CR 562.2-2017/XG-2018`, `Q/CR 563-2017/XG1-2024`).
7. Deduplicate preserving order and join with `"; "`.

## 4. Model-Summary Policy & Canonical URL Policy

- **Model schedules (`models_summary`)**: Approximately `96%` (`4,983` of `5,190`) of active certificates fit intact within `500` characters. For the `207` certificates carrying extensive turnout, frog, bearing, or bogie schedules (`501` to `3,588` characters), entries are truncated cleanly at complete item boundaries under `500` characters (never mid-word or mid-parenthesis) and annotated with `; ... (+N more items; see CRCC certificate annex)` (or `; ... (additional items omitted; see CRCC certificate annex)` for schedules containing internal semicolons or enumeration-comma delimiters) to keep tabular files lightweight and prevent multi-KB CSV cell bloat.
- **Canonical URLs**: Every `chinarailgrid_supplier_url` is emitted ONLY when the joined supplier record is publicly published (`status = 'published'`). Every `chinarailgrid_verify_url` uses the clean canonical portal URL `https://www.chinarailgrid.com/crcc-verify` with zero query parameters, respecting `robots.txt` rules.
