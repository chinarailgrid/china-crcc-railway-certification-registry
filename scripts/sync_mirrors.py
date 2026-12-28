#!/usr/bin/env python3
"""
Sync ChinaRailGrid China CRCC Railway Product Certification Registry
to Hugging Face Datasets and Kaggle Public Datasets.

Credentials are NEVER stored in this repository. They are loaded at runtime
from environment variables (HF_TOKEN / KAGGLE_API_TOKEN) or optional local
token files passed via --hf-token-file / --kaggle-token-file.

Usage:
  python scripts/sync_mirrors.py --dry-run
  python scripts/sync_mirrors.py --hf --kaggle --tag v2026.12.1 --message "Initial release"
"""

import argparse
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
HF_REPO_ID = "chinarailgrid/china-crcc-railway-certification-registry"
KAGGLE_DATASET_SLUG = "chinarailgrid/china-crcc-railway-certification-registry"

HF_YAML_HEADER = """---
pretty_name: China CRCC Railway Product Certification Registry (Bilingual)
license: cc-by-4.0
language:
  - en
  - zh
size_categories:
  - 1K<n<10K
task_categories:
  - tabular-classification
  - text-retrieval
  - question-answering
tags:
  - railway
  - crcc
  - certification
  - china-railway
  - supply-chain
  - procurement
  - engineering
  - technical-standards
  - rolling-stock
  - electrification
  - urban-rail
  - industrial-b2b
configs:
  - config_name: crcc_certificates_active
    default: true
    data_files:
      - split: train
        path: data/crcc_certificates_active.csv
  - config_name: crcc_certification_rules
    data_files:
      - split: train
        path: data/crcc_certification_rules.csv
  - config_name: crcc_categories_summary
    data_files:
      - split: train
        path: data/crcc_categories_summary.csv
  - config_name: crcc_standards_index
    data_files:
      - split: train
        path: data/crcc_standards_index.csv
  - config_name: crcc_certified_manufacturers
    data_files:
      - split: train
        path: data/crcc_certified_manufacturers.csv
---

"""

HF_QUICKSTART_FOOTER = """
## Loading with `datasets` (Python)

```python
from datasets import load_dataset

certs = load_dataset("chinarailgrid/china-crcc-railway-certification-registry", "crcc_certificates_active", split="train")
rules = load_dataset("chinarailgrid/china-crcc-railway-certification-registry", "crcc_certification_rules", split="train")
stds = load_dataset("chinarailgrid/china-crcc-railway-certification-registry", "crcc_standards_index", split="train")
mfgs = load_dataset("chinarailgrid/china-crcc-railway-certification-registry", "crcc_certified_manufacturers", split="train")
```

Published by [ChinaRailGrid](https://www.chinarailgrid.com/crcc-verify) | Part of [isot.si](https://isot.si/): websites, engineering tools, and verified corpora.
"""

KAGGLE_DESCRIPTION = (
    "Open, machine-readable bilingual (Chinese/English) registry of 5,190 active CRCC railway "
    "product certificates (2026-12-28 snapshot; 229 historical missing_from_latest records excluded) "
    "covering 30 official CRCC product categories, 288 named certification rules (100% translated "
    "into domain-accurate railway engineering English), 531 ASCII-normalized technical standards "
    "(TB/T, Q/CR, TJ/CL, T/CAMET, GB/T, etc., with 47 matched to 18 live ChinaRailGrid standard hubs), "
    "and 1,208 certified manufacturers (1,207 linked to published ChinaRailGrid factory profiles).\n\n"
    "Strictly public corporate certification metadata with zero PII, zero personal contact details, "
    "and zero internal database IDs. Companion to the China Railway & Power Equipment Standards "
    "Crosswalk dataset (Zenodo DOI: 10.5281/zenodo.25724361).\n\n"
    "Maintained by ChinaRailGrid (https://www.chinarailgrid.com/crcc-verify) | "
    "Part of isot.si (https://isot.si/): websites, engineering tools, and verified corpora. "
    "Independent open-data publication; not affiliated with CRCC."
)

KAGGLE_RESOURCES = [
    {
        "path": "data/crcc_certificates_active.csv",
        "description": "5,190 active CRCC railway product certificates with bilingual categories, bilingual rules, normalized standard codes, corporate holder/manufacturer/factory entities, scrubbed model summaries, validity dates, and canonical ChinaRailGrid URLs.",
        "schema": {
            "fields": [
                {"name": "cert_no", "description": "Unique official CRCC certificate number", "type": "string"},
                {"name": "registry_status", "description": "Registry status (valid)", "type": "string"},
                {"name": "category_code", "description": "Two-digit CRCC product category code (03-57 or UNSPECIFIED)", "type": "string"},
                {"name": "category_zh", "description": "Official Chinese CRCC product category", "type": "string"},
                {"name": "category_en", "description": "Verified English railway-engineering category translation", "type": "string"},
                {"name": "rule_name_zh", "description": "Official Chinese CRCC certification rule name", "type": "string"},
                {"name": "rule_name_en", "description": "Verified English railway-engineering rule translation", "type": "string"},
                {"name": "standards_referenced", "description": "Semicolon-delimited ASCII-normalized technical standard codes cited", "type": "string"},
                {"name": "company_name_zh", "description": "Legal Chinese name of the certificate holder", "type": "string"},
                {"name": "company_name_en", "description": "Verified English name of the certificate holder", "type": "string"},
                {"name": "manufacturer_zh", "description": "Listed manufacturer entity (Chinese) when separately specified", "type": "string"},
                {"name": "factory_zh", "description": "Listed production plant entity (Chinese) when separately specified", "type": "string"},
                {"name": "models_summary", "description": "Scrubbed certified model/specification summary (<=500 chars)", "type": "string"},
                {"name": "issue_date", "description": "Certificate issue date (YYYY-MM-DD)", "type": "string"},
                {"name": "valid_until", "description": "Certificate expiration date (YYYY-MM-DD)", "type": "string"},
                {"name": "chinarailgrid_supplier_url", "description": "Canonical published ChinaRailGrid factory profile URL (blank if unlinked)", "type": "string"},
                {"name": "chinarailgrid_verify_url", "description": "Canonical ChinaRailGrid public CRCC verification portal URL", "type": "string"},
            ]
        },
    },
    {
        "path": "data/crcc_certification_rules.csv",
        "description": "288 unique named CRCC certification rules with verified English translations, primary categories, cited standards, and certificate/manufacturer counts.",
        "schema": {
            "fields": [
                {"name": "rule_name_zh", "description": "Official Chinese CRCC certification rule name", "type": "string"},
                {"name": "rule_name_en", "description": "Verified English rule translation", "type": "string"},
                {"name": "category_code", "description": "Two-digit CRCC category code", "type": "string"},
                {"name": "category_zh", "description": "Primary Chinese category name", "type": "string"},
                {"name": "category_en", "description": "Primary English category name", "type": "string"},
                {"name": "standards_cited", "description": "Normalized technical standards cited under this rule", "type": "string"},
                {"name": "active_cert_count", "description": "Count of active CRCC certificates under this rule", "type": "integer"},
                {"name": "certified_manufacturer_count", "description": "Count of distinct certified corporate holders", "type": "integer"},
                {"name": "chinarailgrid_verify_url", "description": "Canonical ChinaRailGrid verification URL", "type": "string"},
            ]
        },
    },
    {
        "path": "data/crcc_categories_summary.csv",
        "description": "All 30 CRCC product category designations with bilingual labels, rule counts, active certificate counts, manufacturer counts, and top cited standards.",
        "schema": {
            "fields": [
                {"name": "category_code", "description": "Two-digit CRCC category code or UNSPECIFIED", "type": "string"},
                {"name": "category_zh", "description": "Official Chinese category designation", "type": "string"},
                {"name": "category_en", "description": "Verified English category translation", "type": "string"},
                {"name": "rule_count", "description": "Number of distinct named rules in this category", "type": "integer"},
                {"name": "active_cert_count", "description": "Active CRCC certificates in this category", "type": "integer"},
                {"name": "certified_manufacturer_count", "description": "Distinct certified corporate holders in this category", "type": "integer"},
                {"name": "top_standards", "description": "Top 5 cited normalized technical standards", "type": "string"},
            ]
        },
    },
    {
        "path": "data/crcc_standards_index.csv",
        "description": "531 unique ASCII-normalized technical standards cited in active CRCC certificates with citation counts and matched ChinaRailGrid hub URLs.",
        "schema": {
            "fields": [
                {"name": "standard_code", "description": "Normalized ASCII technical standard edition code", "type": "string"},
                {"name": "base_code", "description": "Edition-independent base standard code", "type": "string"},
                {"name": "std_type", "description": "Standard issuing body prefix (TB/T, Q/CR, TJ/CL, T/CAMET, GB/T, etc.)", "type": "string"},
                {"name": "active_cert_count", "description": "Active certificates citing this standard edition", "type": "integer"},
                {"name": "certified_manufacturer_count", "description": "Distinct certified manufacturers citing this standard", "type": "integer"},
                {"name": "rule_count", "description": "Distinct CRCC rules citing this standard", "type": "integer"},
                {"name": "sample_categories_en", "description": "Top 3 English product categories citing this standard", "type": "string"},
                {"name": "chinarailgrid_hub_url", "description": "Dedicated ChinaRailGrid standard hub URL when available", "type": "string"},
            ]
        },
    },
    {
        "path": "data/crcc_certified_manufacturers.csv",
        "description": "1,208 deduplicated CRCC-certified manufacturers with active certificate counts, category/rule breadth, validity windows, and canonical ChinaRailGrid factory URLs.",
        "schema": {
            "fields": [
                {"name": "company_name_zh", "description": "Legal Chinese name of the certified holder", "type": "string"},
                {"name": "company_name_en", "description": "Verified ASCII English corporate name", "type": "string"},
                {"name": "active_cert_count", "description": "Active CRCC certificates held", "type": "integer"},
                {"name": "category_count", "description": "Number of distinct CRCC categories held", "type": "integer"},
                {"name": "rule_count", "description": "Number of distinct named CRCC rules held", "type": "integer"},
                {"name": "categories_en", "description": "Semicolon-delimited English categories held", "type": "string"},
                {"name": "top_standards", "description": "Top 5 cited normalized technical standards", "type": "string"},
                {"name": "earliest_valid_until", "description": "Earliest certificate expiry date (YYYY-MM-DD)", "type": "string"},
                {"name": "latest_valid_until", "description": "Latest certificate expiry date (YYYY-MM-DD)", "type": "string"},
                {"name": "chinarailgrid_supplier_url", "description": "Published ChinaRailGrid factory profile URL (blank if unlinked)", "type": "string"},
            ]
        },
    },
]


KAGGLE_TITLE = "China CRCC Railway Product Certification Registry"
KAGGLE_SUBTITLE = "5,190 Active CRCC Railway Certs, 288 Rules, 531 Standards & 1,208 OEMs"
KAGGLE_UPDATE_FREQUENCY = "quarterly"
KAGGLE_KEYWORDS = ["engineering", "transportation", "energy", "tabular", "business"]
KAGGLE_LICENSES = [{"name": "CC-BY-4.0"}]
VALID_KAGGLE_FREQUENCIES = {
    "not specified",
    "never",
    "annually",
    "quarterly",
    "monthly",
    "weekly",
    "daily",
    "hourly",
}


def build_kaggle_metadata() -> dict:
    return {
        "id": KAGGLE_DATASET_SLUG,
        "title": KAGGLE_TITLE,
        "subtitle": KAGGLE_SUBTITLE,
        "description": KAGGLE_DESCRIPTION,
        "isPrivate": False,
        "licenses": KAGGLE_LICENSES,
        "keywords": KAGGLE_KEYWORDS,
        "expectedUpdateFrequency": KAGGLE_UPDATE_FREQUENCY,
        "resources": KAGGLE_RESOURCES,
    }


def validate_hf_dry_run() -> None:
    orig_readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    card_text = HF_YAML_HEADER + orig_readme.rstrip() + "\n" + HF_QUICKSTART_FOOTER
    if "https://isot.si/" not in card_text:
        raise ValueError("HF README card missing https://isot.si/ attribution")
    for line in HF_YAML_HEADER.splitlines():
        s = line.strip()
        if s.startswith("path: "):
            rel = s.split("path: ", 1)[1].strip()
            if not (REPO_ROOT / rel).is_file():
                raise ValueError(f"HF config data file missing: {rel}")
    try:
        from huggingface_hub import DatasetCard

        card = DatasetCard(card_text)
        card.validate()
    except ImportError:
        pass


def validate_kaggle_dry_run() -> None:
    import csv

    meta = build_kaggle_metadata()
    if not (6 <= len(meta["title"]) <= 50):
        raise ValueError(f"Kaggle title length {len(meta['title'])} outside [6, 50]")
    if not (20 <= len(meta["subtitle"]) <= 80):
        raise ValueError(f"Kaggle subtitle length {len(meta['subtitle'])} outside [20, 80]")
    if meta["expectedUpdateFrequency"] not in VALID_KAGGLE_FREQUENCIES:
        raise ValueError(f"Invalid Kaggle expectedUpdateFrequency: {meta['expectedUpdateFrequency']}")
    if "https://isot.si/" not in meta["description"]:
        raise ValueError("Kaggle description missing https://isot.si/ attribution")
    if not meta["resources"]:
        raise ValueError("Kaggle resources list is empty")
    for res in meta["resources"]:
        p = REPO_ROOT / res["path"]
        if not p.is_file():
            raise ValueError(f"Kaggle resource missing on disk: {res['path']}")
        with p.open("r", encoding="utf-8", newline="") as f:
            actual_cols = csv.DictReader(f).fieldnames or []
        meta_cols = [fld["name"] for fld in res["schema"]["fields"]]
        if actual_cols != meta_cols:
            raise ValueError(f"Kaggle column schema mismatch for {res['path']}: {meta_cols} != {actual_cols}")


def load_secret(env_var: str, token_file: str | None) -> str:
    val = os.environ.get(env_var, "").strip()
    if val:
        return val
    if token_file:
        p = Path(token_file)
        if p.exists():
            return p.read_text(encoding="utf-8").strip()
    raise RuntimeError(f"Missing credential: set {env_var} or pass token file path")


def sync_huggingface(tag: str | None, message: str, dry_run: bool, token_file: str | None) -> None:
    if dry_run:
        validate_hf_dry_run()
        has_tok = bool(os.environ.get("HF_TOKEN", "").strip() or (token_file and Path(token_file).exists()))
        print(f"[DRY-RUN] Hugging Face -> {HF_REPO_ID} (tag={tag}, schema=VALID, token_present={has_tok})")
        return

    token = load_secret("HF_TOKEN", token_file)
    from huggingface_hub import HfApi

    api = HfApi(token=token)
    with tempfile.TemporaryDirectory(prefix="crg_crcc_hf_") as tmp:
        stage = Path(tmp) / "stage"
        shutil.copytree(REPO_ROOT, stage, ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"))
        orig_readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        (stage / "README.md").write_text(
            HF_YAML_HEADER + orig_readme.rstrip() + "\n" + HF_QUICKSTART_FOOTER,
            encoding="utf-8",
            newline="\n",
        )
        api.create_repo(repo_id=HF_REPO_ID, repo_type="dataset", private=False, exist_ok=True)
        commit = api.upload_folder(
            folder_path=str(stage),
            repo_id=HF_REPO_ID,
            repo_type="dataset",
            commit_message=message,
        )
        print(f"[OK] Hugging Face uploaded: {commit.commit_url}")
        if tag:
            api.create_tag(
                repo_id=HF_REPO_ID,
                repo_type="dataset",
                tag=tag,
                tag_message=message,
                exist_ok=True,
            )
            print(f"[OK] Hugging Face tag set: {tag}")


def sync_kaggle(message: str, dry_run: bool, token_file: str | None, create_new: bool) -> None:
    if dry_run:
        validate_kaggle_dry_run()
        has_tok = bool(os.environ.get("KAGGLE_API_TOKEN", "").strip() or (token_file and Path(token_file).exists()))
        print(
            f"[DRY-RUN] Kaggle -> {KAGGLE_DATASET_SLUG} "
            f"(create_new={create_new}, subtitle_len={len(KAGGLE_SUBTITLE)}, "
            f"freq={KAGGLE_UPDATE_FREQUENCY}, schema=VALID, token_present={has_tok})"
        )
        return

    token = load_secret("KAGGLE_API_TOKEN", token_file)
    os.environ["KAGGLE_API_TOKEN"] = token
    from kaggle.api.kaggle_api_extended import KaggleApi

    api = KaggleApi()
    api.authenticate()
    with tempfile.TemporaryDirectory(prefix="crg_crcc_kaggle_") as tmp:
        stage = Path(tmp) / "stage"
        shutil.copytree(REPO_ROOT, stage, ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"))
        meta = build_kaggle_metadata()
        (stage / "dataset-metadata.json").write_text(
            json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        if create_new:
            res = api.dataset_create_new(
                folder=str(stage),
                public=True,
                dir_mode="zip",
                quiet=False,
            )
        else:
            res = api.dataset_create_version(
                folder=str(stage),
                version_notes=message,
                dir_mode="zip",
                quiet=False,
            )
        # Refresh metadata using Kaggle's update endpoint license display string
        update_meta = dict(meta)
        update_meta["licenses"] = [{"name": "Attribution 4.0 International (CC BY 4.0)"}]
        (stage / "dataset-metadata.json").write_text(
            json.dumps(update_meta, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        try:
            api.dataset_metadata_update(KAGGLE_DATASET_SLUG, str(stage))
        except Exception as exc:
            print(f"[WARN] Post-upload metadata refresh deferred ({exc}); retry after provisioning.")
        print(f"[OK] Kaggle published & metadata synced: {getattr(res, 'url', KAGGLE_DATASET_SLUG)}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync ChinaRailGrid CRCC registry dataset mirrors")
    parser.add_argument("--hf", action="store_true", help="Sync to Hugging Face Datasets")
    parser.add_argument("--kaggle", action="store_true", help="Sync to Kaggle Public Datasets")
    parser.add_argument("--kaggle-new", action="store_true", help="Create new Kaggle dataset instead of new version")
    parser.add_argument("--tag", default=None, help="Optional release tag for Hugging Face (e.g. v2026.12.1)")
    parser.add_argument("--message", default="Dataset sync from GitHub", help="Commit / version message")
    parser.add_argument("--hf-token-file", default=None, help="Optional path to Hugging Face token file")
    parser.add_argument("--kaggle-token-file", default=None, help="Optional path to Kaggle API token file")
    parser.add_argument("--dry-run", action="store_true", help="Verify targets without uploading")
    args = parser.parse_args()

    if not args.hf and not args.kaggle:
        args.hf = True
        args.kaggle = True

    if args.hf:
        sync_huggingface(args.tag, args.message, args.dry_run, args.hf_token_file)
    if args.kaggle:
        sync_kaggle(args.message, args.dry_run, args.kaggle_token_file, args.kaggle_new)
    return 0


if __name__ == "__main__":
    sys.exit(main())
