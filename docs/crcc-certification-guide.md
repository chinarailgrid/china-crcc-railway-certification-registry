# CRCC Railway Product Certification & EPC Procurement Verification Guide

This guide explains how international railway EPC contractors, utilities, metro operators, and sourcing engineers can use the **China CRCC Railway Product Certification Registry** dataset during supplier pre-qualification and bid technical evaluation.

## 1. Mainline Railway (`03` to `17`) vs. Urban Rail Transit (`51` to `57`)

CRCC organizes its railway product certification directory into two primary numeric series:

- **Mainline & High-Speed Railway Series (`03` to `17`)**: Covers locomotives (`03`, `05`), freight and passenger railcars (`06`, `07`, `08`), high-speed EMUs (`09`, `10`), signaling (`11`), communications (`12`), track superstructure (`13`, the largest category at `1,930` active certificates), track maintenance tools (`14`), traction power supply and overhead catenary systems (`15`, `1,007` active certificates), freight transport packaging/EOT devices (`16`), and heavy track maintenance machinery (`17`).
- **Urban Rail Transit & Intercity Series (`51` to `57`)**: Covers metro/urban rail rolling stock (`51`), DC/AC urban rail traction power supply (`52`), urban rail track works (`53`), urban rail signaling (`54`), station platform screen doors (`55`), CBTC safety control systems (`56`), and regenerative/new-energy traction products (`57`).

**Procurement takeaway**: A supplier holding CRCC certification for a mainline `25 kV / 27.5 kV` AC traction product (category `15`) is NOT automatically certified for a `750 V / 1500 V` DC metro rigid overhead conductor rail (category `52`). Always check both `category_code` and `rule_name_en`.

## 2. Verifying Three Corporate Entities: Holder vs. Manufacturer vs. Factory

CRCC certificates distinguish three corporate roles that international buyers frequently conflate:

1. **Certificate Holder (`company_name_zh` / `company_name_en`)**: The legal entity that applied for and holds the certificate (often a group headquarters, engineering subsidiary, or system integrator).
2. **Manufacturer (`manufacturer_zh`)**: The legal entity owning the product design and quality-management responsibility. In this snapshot, **`144` active certificates** list a `manufacturer_zh` different from `company_name_zh`.
3. **Production Plant (`factory_zh`)**: The physical manufacturing facility inspected during CRCC factory audits and surveillance. In this snapshot, **`229` active certificates** list a `factory_zh` different from `company_name_zh`.

**Procurement takeaway**: Before scheduling Factory Acceptance Testing (FAT) or auditing an OEM plant, verify that the plant executing your purchase order matches `factory_zh` on the active CRCC certificate, not merely a parent group or trading intermediary.

## 3. Detecting Superseded Technical Standard Editions

Because CRCC certificates typically carry a 5-year validity period (`issue_date` `2021-12-29` to `2026-12-23`; `valid_until` `2026-12-28` to `2031-12-22`), an active certificate may still cite an earlier standard edition during the transition window after a new standard takes effect.

By joining `crcc_standards_index.csv` (`base_code` / `standard_code`) against the sister open dataset [China Railway & Power Equipment Standards Crosswalk](https://github.com/chinarailgrid/china-railway-power-standards-crosswalk) ([DOI `10.5281/zenodo.25724361`](https://doi.org/10.5281/zenodo.25724361)), engineers can immediately spot active transition gaps, such as:

- **Copper Alloy Contact Wires**: `43` active CRCC certificates currently cite `TB/T 2809-2017` while `TB/T 2809-2026` enters transition.
- **27.5 kV Traction Power Cables**: `26` active certificates cite `GB/T 28427-2012` while `GB/T 28427-2026` takes effect in `2026`.
- **Mainline Pantographs**: `1` active certificate cites `GB/T 21561.1-2018` alongside the `GB/T 21561.1-2025` revision.

When drafting international EPC specifications, specify whether bidders must provide updated type-test reports to the newest `TB/T` or `GB/T` edition (and corresponding `EN` / `IEC` contract equivalents).

## 4. Pre-PO Due-Diligence Checklist

1. **Check live status**: Confirm `cert_no` is currently active (not suspended, revoked, or expired) at [https://www.chinarailgrid.com/crcc-verify](https://www.chinarailgrid.com/crcc-verify) or CRCC's official portal.
2. **Verify exact model scope**: Confirm the exact model code / drawing number on your Bill of Materials appears in the full CRCC certificate annex (especially for the `207` certificates whose `models_summary` indicates additional annex items).
3. **Check expiry buffer**: Use `valid_until` (`earliest_valid_until` / `latest_valid_until` in `crcc_certified_manufacturers.csv`) to identify certificates expiring before your scheduled delivery or FAT date.
4. **Match production site**: Cross-check `factory_zh` against your factory audit target and confirm production capabilities via the linked `chinarailgrid_supplier_url`.
5. **Request direct OEM quotes**: Verified factory profiles on [https://www.chinarailgrid.com/suppliers](https://www.chinarailgrid.com/suppliers) and multi-item RFQ routing at [https://www.chinarailgrid.com/rfq](https://www.chinarailgrid.com/rfq) help separate certified OEM plants from unverified brokers.
