#!/usr/bin/env python3
"""
Zero-dependency integrity, bilingual-quality, and PII/secret hygiene validator
for the ChinaRailGrid China CRCC Railway Product Certification Registry dataset.
"""

import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

EXPECTED_TABLES = {
    "crcc_certificates_active": {
        "rows": 5190,
        "pk": "cert_no",
        "cols": [
            "cert_no",
            "registry_status",
            "category_code",
            "category_zh",
            "category_en",
            "rule_name_zh",
            "rule_name_en",
            "standards_referenced",
            "company_name_zh",
            "company_name_en",
            "manufacturer_zh",
            "factory_zh",
            "models_summary",
            "issue_date",
            "valid_until",
            "chinarailgrid_supplier_url",
            "chinarailgrid_verify_url",
        ],
        "non_empty": [
            "cert_no",
            "registry_status",
            "category_code",
            "category_zh",
            "category_en",
            "company_name_zh",
            "company_name_en",
            "issue_date",
            "valid_until",
            "chinarailgrid_verify_url",
        ],
        "no_cjk": [
            "cert_no",
            "registry_status",
            "category_code",
            "category_en",
            "rule_name_en",
            "standards_referenced",
            "company_name_en",
            "issue_date",
            "valid_until",
            "chinarailgrid_supplier_url",
            "chinarailgrid_verify_url",
        ],
        "int_cols": [],
    },
    "crcc_certification_rules": {
        "rows": 288,
        "pk": "rule_name_zh",
        "cols": [
            "rule_name_zh",
            "rule_name_en",
            "category_code",
            "category_zh",
            "category_en",
            "standards_cited",
            "active_cert_count",
            "certified_manufacturer_count",
            "chinarailgrid_verify_url",
        ],
        "non_empty": [
            "rule_name_zh",
            "rule_name_en",
            "category_code",
            "category_zh",
            "category_en",
            "active_cert_count",
            "certified_manufacturer_count",
            "chinarailgrid_verify_url",
        ],
        "no_cjk": [
            "rule_name_en",
            "category_code",
            "category_en",
            "standards_cited",
            "chinarailgrid_verify_url",
        ],
        "int_cols": ["active_cert_count", "certified_manufacturer_count"],
    },
    "crcc_categories_summary": {
        "rows": 30,
        "pk": "category_zh",
        "cols": [
            "category_code",
            "category_zh",
            "category_en",
            "rule_count",
            "active_cert_count",
            "certified_manufacturer_count",
            "top_standards",
        ],
        "non_empty": [
            "category_code",
            "category_zh",
            "category_en",
            "rule_count",
            "active_cert_count",
            "certified_manufacturer_count",
        ],
        "no_cjk": ["category_code", "category_en", "top_standards"],
        "int_cols": ["rule_count", "active_cert_count", "certified_manufacturer_count"],
    },
    "crcc_standards_index": {
        "rows": 531,
        "pk": "standard_code",
        "cols": [
            "standard_code",
            "base_code",
            "std_type",
            "active_cert_count",
            "certified_manufacturer_count",
            "rule_count",
            "sample_categories_en",
            "chinarailgrid_hub_url",
        ],
        "non_empty": [
            "standard_code",
            "base_code",
            "std_type",
            "active_cert_count",
            "certified_manufacturer_count",
            "rule_count",
            "sample_categories_en",
        ],
        "no_cjk": [
            "standard_code",
            "base_code",
            "std_type",
            "sample_categories_en",
            "chinarailgrid_hub_url",
        ],
        "int_cols": ["active_cert_count", "certified_manufacturer_count", "rule_count"],
    },
    "crcc_certified_manufacturers": {
        "rows": 1208,
        "pk": "company_name_zh",
        "cols": [
            "company_name_zh",
            "company_name_en",
            "active_cert_count",
            "category_count",
            "rule_count",
            "categories_en",
            "top_standards",
            "earliest_valid_until",
            "latest_valid_until",
            "chinarailgrid_supplier_url",
        ],
        "non_empty": [
            "company_name_zh",
            "company_name_en",
            "active_cert_count",
            "category_count",
            "rule_count",
            "categories_en",
            "earliest_valid_until",
            "latest_valid_until",
        ],
        "no_cjk": [
            "company_name_en",
            "categories_en",
            "top_standards",
            "earliest_valid_until",
            "latest_valid_until",
            "chinarailgrid_supplier_url",
        ],
        "int_cols": ["active_cert_count", "category_count", "rule_count"],
    },
}

CJK_RE = re.compile(r"[\u4e00-\u9fff]")
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
MOBILE_RE = re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")
USCC_RE = re.compile(r"\b9[123]\d{6}[0-9A-HJ-NPQRTUWXY]{10}\b")
OCTET = r"(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)"
SECRET_RE = re.compile(
    r"(?:(?:^|[\s(\"])\\\\[A-Za-z][A-Za-z0-9_-]{3,}\\(?!\\)|"
    rf"(?<![A-Za-z0-9_.-])(?:{OCTET}\.){{3}}{OCTET}(?![A-Za-z0-9_.-])|"
    r"\b[A-Za-z]:\\[A-Za-z0-9_.-]+\\|"
    r"\b(?:hf|ghp|gho|github_pat)_[A-Za-z0-9]{20,}\b|"
    r"\bKGAT_[A-Za-z0-9]{16,}\b|"
    r"BEGIN [A-Z ]*PRIVATE KEY)"
)


def main() -> int:
    errors = 0
    loaded: dict[str, list[dict]] = {}

    # 1. Per-table schema, row count, PK uniqueness, CJK, URL, date, and CSV/JSON parity checks
    for name, spec in EXPECTED_TABLES.items():
        csv_path = DATA / f"{name}.csv"
        json_path = DATA / f"{name}.json"
        if not csv_path.is_file() or not json_path.is_file():
            print(f"[FAIL] missing pair for {name}")
            errors += 1
            continue

        with csv_path.open("r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            cols = reader.fieldnames or []
            csv_rows = list(reader)

        try:
            json_rows = json.loads(json_path.read_text(encoding="utf-8"))
        except Exception as exc:
            print(f"[FAIL] {name}.json invalid JSON: {exc}")
            errors += 1
            continue

        loaded[name] = csv_rows
        bad = 0

        if cols != spec["cols"]:
            print(f"[FAIL] {name}.csv columns mismatch: got {cols}")
            bad += 1
        if len(csv_rows) != spec["rows"]:
            print(f"[FAIL] {name}.csv row count {len(csv_rows)} != expected {spec['rows']}")
            bad += 1
        if len(json_rows) != len(csv_rows):
            print(f"[FAIL] {name} JSON/CSV length mismatch: {len(json_rows)} vs {len(csv_rows)}")
            bad += 1

        # Exact CSV/JSON parity check
        parity_bad = 0
        for cr, jr in zip(csv_rows, json_rows):
            norm_jr = {k: str(v) for k, v in jr.items()}
            if norm_jr != cr:
                parity_bad += 1
        if parity_bad:
            print(f"[FAIL] {name} JSON/CSV value parity mismatches: {parity_bad}")
            bad += 1

        # Primary key uniqueness
        pks = [r[spec["pk"]] for r in csv_rows]
        if len(set(pks)) != len(pks):
            print(f"[FAIL] {name} duplicate primary keys in {spec['pk']}")
            bad += 1

        # Required non-empty, no-CJK, URL, and date checks
        cjk_bad = 0
        empty_bad = 0
        url_bad = 0
        date_bad = 0
        dash_bad = 0
        for r in csv_rows:
            for col in spec["non_empty"]:
                if not (r.get(col) or "").strip():
                    empty_bad += 1
            for col in spec["no_cjk"]:
                val = r.get(col) or ""
                if CJK_RE.search(val):
                    cjk_bad += 1
                if "\u2014" in val or "\u2013" in val:
                    dash_bad += 1
            for k, v in r.items():
                if "url" in k and v:
                    if not v.startswith("https://www.chinarailgrid.com/") or "?" in v:
                        url_bad += 1
                if k in ("issue_date", "valid_until", "earliest_valid_until", "latest_valid_until"):
                    if not ISO_DATE_RE.match(v or ""):
                        date_bad += 1
            if "issue_date" in r and "valid_until" in r:
                if r["issue_date"] > r["valid_until"]:
                    date_bad += 1
            if "earliest_valid_until" in r and "latest_valid_until" in r:
                if r["earliest_valid_until"] > r["latest_valid_until"]:
                    date_bad += 1

        if any((empty_bad, cjk_bad, url_bad, date_bad, dash_bad)):
            bad += 1

        status = "PASS" if bad == 0 else "FAIL"
        print(
            f"[{status}] {name}: rows={len(csv_rows)}, parity_err={parity_bad}, "
            f"empty_err={empty_bad}, cjk_err={cjk_bad}, url_err={url_bad}, "
            f"date_err={date_bad}, dash_err={dash_bad}"
        )
        if bad:
            errors += 1

    # 2. Cross-table relational & mathematical consistency
    if len(loaded) == len(EXPECTED_TABLES):
        certs = loaded["crcc_certificates_active"]
        rules = loaded["crcc_certification_rules"]
        cats = loaded["crcc_categories_summary"]
        stds = loaded["crcc_standards_index"]
        mfgs = loaded["crcc_certified_manufacturers"]

        cat_sum = sum(int(r["active_cert_count"]) for r in cats)
        mfg_sum = sum(int(r["active_cert_count"]) for r in mfgs)
        rule_sum = sum(int(r["active_cert_count"]) for r in rules)
        named_certs = sum(1 for c in certs if c["rule_name_zh"])
        max_model_len = max(len(c["models_summary"]) for c in certs)

        rule_map = {r["rule_name_zh"]: r for r in rules}
        cat_set = {r["category_zh"] for r in cats}
        std_set = {r["standard_code"] for r in stds}
        mfg_set = {r["company_name_zh"] for r in mfgs}

        rel_errs = 0
        trunc_errs = 0
        if cat_sum != len(certs) or mfg_sum != len(certs) or rule_sum != named_certs:
            rel_errs += 1
        if max_model_len > 500:
            rel_errs += 1
        for c in certs:
            if c["category_zh"] not in cat_set:
                rel_errs += 1
            if c["rule_name_zh"]:
                if c["rule_name_zh"] not in rule_map:
                    rel_errs += 1
                elif c["rule_name_en"] != rule_map[c["rule_name_zh"]]["rule_name_en"]:
                    rel_errs += 1
            if c["company_name_zh"] not in mfg_set:
                rel_errs += 1
            if c["standards_referenced"]:
                for sc in c["standards_referenced"].split("; "):
                    if sc not in std_set:
                        rel_errs += 1
            ms = c["models_summary"]
            if "see CRCC certificate annex" in ms:
                if not re.search(r"; \.\.\. \((?:\+\d+ more items|additional items omitted); see CRCC certificate annex\)$", ms):
                    trunc_errs += 1
        for m in mfgs:
            if int(m["category_count"]) != len(m["categories_en"].split("; ")):
                rel_errs += 1

        print(
            f"[{'PASS' if (rel_errs == 0 and trunc_errs == 0) else 'FAIL'}] cross-table integrity: "
            f"cat_sum={cat_sum}, mfg_sum={mfg_sum}, rule_sum={rule_sum}/{named_certs}, "
            f"max_models_len={max_model_len}, rel_errs={rel_errs}, trunc_errs={trunc_errs}"
        )
        if rel_errs or trunc_errs:
            errors += 1

    # 3. PII & secret hygiene across ALL repository files
    pii_hits = 0
    secret_hits = 0
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file() or ".git" in p.parts or "__pycache__" in p.parts:
            continue
        if p.name == "validate_dataset.py":
            continue
        txt = p.read_text(encoding="utf-8")
        if EMAIL_RE.search(txt) or MOBILE_RE.search(txt) or USCC_RE.search(txt):
            print(f"[FAIL] PII pattern matched in {p.relative_to(ROOT)}")
            pii_hits += 1
        if SECRET_RE.search(txt):
            print(f"[FAIL] secret/internal pattern matched in {p.relative_to(ROOT)}")
            secret_hits += 1
        if p.parent == DATA and re.search(r'"[^"]*(_id|_key)"\s*:', txt):
            print(f"[FAIL] internal DB key leaked in {p.relative_to(ROOT)}")
            secret_hits += 1
    print(f"[{'PASS' if (pii_hits == 0 and secret_hits == 0) else 'FAIL'}] hygiene scan: pii_hits={pii_hits}, secret_hits={secret_hits}")
    if pii_hits or secret_hits:
        errors += 1

    # 4. Markdown / metadata formatting, zero em-dashes, and README-vs-CSV exact numbers
    doc_files = [
        ROOT / "README.md",
        ROOT / "LICENSE",
        ROOT / "CITATION.cff",
        ROOT / ".zenodo.json",
        ROOT / "scripts" / "sync_mirrors.py",
        *sorted((ROOT / "docs").glob("*.md")),
    ]
    for df in doc_files:
        txt = df.read_text(encoding="utf-8")
        has_em = "\u2014" in txt or "\u2013" in txt
        has_rel = "](/suppliers/" in txt or "](/standards/" in txt or "](/crcc-verify" in txt
        ok = (not has_em) and (not has_rel)
        print(f"[{'PASS' if ok else 'FAIL'}] {df.relative_to(ROOT)}: em_or_en_dash={has_em}, rel_site_link={has_rel}")
        if not ok:
            errors += 1

    readme_txt = (ROOT / "README.md").read_text(encoding="utf-8")
    required_readme_tokens = [
        "5,190",
        "288",
        "30",
        "531",
        "1,208",
        "229",
        "2026-12-28",
        "10.5281/zenodo.25724361",
        "https://www.chinarailgrid.com/crcc-verify",
        "https://isot.si/",
    ]
    missing_tokens = [t for t in required_readme_tokens if t not in readme_txt]
    print(f"[{'PASS' if not missing_tokens else 'FAIL'}] README number & link parity: missing={missing_tokens}")
    if missing_tokens:
        errors += 1

    # 5. Mirror script schema parity (Hugging Face & Kaggle)
    try:
        sys.path.insert(0, str(ROOT / "scripts"))
        import sync_mirrors as sm

        sm.validate_hf_dry_run()
        sm.validate_kaggle_dry_run()
        print("[PASS] mirror metadata parity: HF YAML + Kaggle schema/resources 1:1 verified")
    except Exception as exc:
        print(f"[FAIL] mirror metadata parity: {exc}")
        errors += 1

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
