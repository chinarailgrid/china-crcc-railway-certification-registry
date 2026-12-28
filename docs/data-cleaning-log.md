# Data Cleaning & Audit Log

## 1. Snapshot Provenance

- **Snapshot Timestamp (UTC)**: `2026-12-28T02:30:01Z` (`2026-12-28`)
- **Total Public Registry Ledger Tracked**: `5,419` CRCC certificates
  - **Included (`registry_status = 'valid'`)**: `5,190` active certificates (`100%` unique `cert_no`)
  - **Excluded (`registry_status = 'missing_from_latest'`)**: `229` historical certificates across `84` companies that appeared in prior snapshots (`2026-12-04` to `2026-12-21`) and were absent from the `2026-12-28` active registry. Excluding them ensures downstream analysts never mistake lapsed or withdrawn entries for active certifications.

## 2. Upstream CRCC Registry Quirks Preserved Transparently

Rather than silently mutating official Chinese registry designations, this dataset preserves official `category_zh` and `rule_name_zh` text verbatim and documents every upstream quirk:

1. **Dual-Wording Category Pairs (8 numeric codes)**: CRCC's public announcements contain historical and updated Chinese wording for the same two-digit category code across `8` codes (`08`, `16`, `17`, `51`, `52`, `53`, `55`, `56`), yielding `30` distinct `category_zh` strings across `21` numeric codes plus `1` unclassified notice category. Specifically:
   - `08`: `08机车车辆部件` (`6`) and `08铁路机车车辆通用零部件` (`1`)
   - `16`: `16铁路运输包装及设备` (`26`) and `16铁路运输包装及装备` (`13`)
   - `17`: `17大型养路机械零部件` (`3`) and `17铁路养路机械` (`1`)
   - `51`: `51城市轨道交通机车辆产品` (`48`) and `51城轨车辆及零部件` (`13`)
   - `52`: `52城轨牵引供电产品` (`57`) and `52城市轨道交通牵引供电产品` (`24`)
   - `53`: `53城轨工务产品` (`91`) and `53城市轨道交通工务产品` (`16`)
   - `55`: `55城际车站设备` (`8`) and `55城市轨道交通车站设备` (`6`)
   - `56`: `56城轨安全控制类产品` (`21`) and `56安全控制类` (`20`)
   - Analysts aggregating by sector should group on `category_code`. All `19` certification rules that span two wording variants share a single identical `category_code` (`0` rules cross different numeric codes); in `crcc_certification_rules.csv`, each rule lists its modal (most frequent) `category_zh`.
2. **Notice-Only Records Without Published Rule Titles (`2` certificates)**: Certificates `CRCC10225RQ0001R0M` and `CRCC10225RQ0002R0M` carry upstream category `（公告规则号 22.04.5301，类别待核）` and omit `rule_name`, `standard`, and `models` in the public announcement. They are assigned `category_code = "UNSPECIFIED"`, `category_en = "Unclassified (CRCC Notice Rule 22.04.5301)"`, and empty `rule_name_zh` / `rule_name_en` rather than fabricating unverified rule titles. Consequently, `crcc_certification_rules.csv` indexes all `288` named rules covering `5,188` certificates.
3. **Upstream Rule-Name Punctuation Variants (`2` pairs)**: CRCC's upstream registry publishes two pairs of rule strings differing only by half-width vs. full-width punctuation or an extra space:
   - `扣件-金属类部件` (`51` certs) vs. `扣件－金属类部件` (`194` certs), both translated to `Rail Fastening Systems: Metallic Components`
   - `电动隔离开关(含接触网用)和接地开关` (`61` certs) vs. `电动隔离开关（含接触网用）和 接地开关` (`1` cert), both translated to `Motor-Operated Disconnectors (Including OCS Type) and Earthing Switches`
   - Both verbatim Chinese strings are retained so exact-string queries against official CRCC announcements match 1:1; analysts aggregating by product rule can group on `rule_name_en`.

## 3. Normalization & Cleaning Applied

1. **100% Bilingual Coverage**: All `30` categories, all `288` named certification rules, and all `1,208` certified manufacturer names have verified English text with `0` residual CJK characters. One curly apostrophe (`’`) in `company_name_en` was normalized to ASCII `'`, yielding `100%` pure-ASCII English corporate names.
2. **Technical Standards Normalization (`491` raw strings -> `531` unique normalized codes)**:
   - Stripped Chinese amendment suffixes (`和第1号修改单`, `和第1、2、3号修改单`), appendix tags (`附录C`, `附录F`), and parenthetical clause exclusions including `3` nested-parenthesis exclusions (`CZJS/T 0028-2015`, `T/CAMET 04018.1-2019`, `T/CAMET 04018.2-2019`).
   - Fixed prefix typos (`GB /T`, `Q/CR749.3`, `CRCC/T(GW)002`, `CRCC/T007`) and standardized `21` China Railway (`Q/CR`) amendment codes to `/XG`-delimited format (`Q/CR 562.2-2017/XG-2018`, `Q/CR 563-2017/XG1-2024`, etc.).
   - Cross-matched `47` cited standards to `18` live ChinaRailGrid bilingual standard hubs (`https://www.chinarailgrid.com/standards/<slug>`).
3. **Model Schedule Scrubbing (`models_summary`)**: Replaced Unicode fraction slash (`∕`, U+2215) with `/`, replaced Unicode em/en-dashes with `-`, collapsed stray whitespace, and capped `207` schedules exceeding `500` characters cleanly at complete item boundaries (`max = 499` chars, respecting both top-level semicolons and Chinese enumeration commas with zero mid-word or mid-parenthesis slices).
4. **Canonical Supplier URL Hygiene**: Linked `5,188` certificates (`1,207` manufacturers) to verified published ChinaRailGrid factory pages. Left `chinarailgrid_supplier_url` empty (`""`) for the `2` active certificates (`CRCC10226P12230R2M-001`, `CRCC10226P12230R2M-002`) whose manufacturer had no published profile at snapshot time, ensuring zero broken or draft URLs.

## 4. Privacy, PII & Security Hygiene Verification

Automated regex auditing across all CSV, JSON, and Markdown files verified:
- **Zero personal contact data**: `0` email addresses, `0` Chinese mobile numbers (`1[3-9]\d{9}`), `0` telephone/fax/WeChat/QQ contact entries, and `0` street addresses. (Note: `26` EMU wheelset/spring/bogie certificates contain 11-digit CRH/Fuxing engineering drawing numbers such as `TCF00000033403` and `CCD00000164537`, which are railway drawing identifiers, not telephone numbers.)
- **Zero internal identifiers or secrets**: Excluded internal database keys, internal ingestion identifiers, unpublished supplier profiles, Unified Social Credit Codes, internal infrastructure hostnames, IP addresses, local filesystem paths, and API credentials.
