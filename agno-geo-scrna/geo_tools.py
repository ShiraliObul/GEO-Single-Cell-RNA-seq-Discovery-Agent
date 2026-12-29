import csv
import gzip
import json
import re
from pathlib import Path
from urllib.parse import urlparse

from Bio import Entrez
from config import NCBI_EMAIL, NCBI_API_KEY, OUTPUT_DIR
from typing import Any

Entrez.email = NCBI_EMAIL
if NCBI_API_KEY:
    Entrez.api_key = NCBI_API_KEY


def search_geo_studies(query: str, limit: int = 50) -> list:
    """Search NCBI GEO DataSets for GEO Series candidates.

    Args:
        query: Biological search query using Entrez syntax.
        limit: Maximum number of candidate records.
    """
    handle = Entrez.esearch(
        db="gds",
        term=f"({query}) AND gse[ETYP]",
        retmax=min(max(limit, 1), 200),
        retmode="xml",
    )
    result = Entrez.read(handle)
    handle.close()

    ids = result.get("IdList", [])
    if not ids:
        return []

    handle = Entrez.esummary(
        db="gds",
        id=",".join(ids),
        retmode="xml",
    )
    summaries = Entrez.read(handle)
    handle.close()

    records = summaries["DocumentSummarySet"]["DocumentSummary"]
    studies = []

    for record in records:
        accession = str(record.get("Accession", ""))

        if not re.fullmatch(r"GSE\d+", accession):
            continue

        studies.append({
            "accession": accession,
            "title": str(record.get("title", "")),
            "summary": str(record.get("summary", "")),
            "organism": str(record.get("taxon", "")),
            "platform": str(record.get("GPL", "")),
            "geo_url": (
                "https://www.ncbi.nlm.nih.gov/geo/query/"
                f"acc.cgi?acc={accession}"
            ),
        })

    return studies


def _geo_soft_url(accession: str) -> str:
    """Construct the GEO Series family SOFT download URL."""
    folder = accession[:-3] + "nnn"

    return (
        "https://ftp.ncbi.nlm.nih.gov/geo/series/"
        f"{folder}/{accession}/soft/"
        f"{accession}_family.soft.gz"
    )


def inspect_geo_series(accession: str) -> dict:
    """Retrieve GEO Series and GSM-level metadata.

    Args:
        accession: GEO Series accession, such as GSE123456.
    """
    accession = accession.strip().upper()

    if not re.fullmatch(r"GSE\d+", accession):
        raise ValueError("Provide a valid GSE accession.")

    import requests

    response = requests.get(
        _geo_soft_url(accession),
        timeout=90,
    )
    response.raise_for_status()

    series = {}
    samples = []
    current_sample = None

    with gzip.GzipFile(fileobj=__import__("io").BytesIO(
        response.content
    )) as gz:

        for raw_line in gz:
            line = raw_line.decode(
                "utf-8", errors="replace"
            ).strip()

            if line.startswith("^SAMPLE ="):
                current_sample = {
                    "gsm": line.split("=", 1)[1].strip(),
                    "title": "",
                    "source": "",
                    "characteristics": [],
                    "platform": "",
                    "supplementary_files": [],
                }
                samples.append(current_sample)
                continue

            if line.startswith("^SERIES ="):
                continue

            if line.startswith("^PLATFORM ="):
                continue

            if line.startswith("^"):
                current_sample = None
                continue

            if line.startswith("!Series_") and current_sample is None:
                key, value = line.split("=", 1)
                series.setdefault(key.strip(), []).append(
                    value.strip()
                )
                continue

            if line.startswith("!Sample_") and current_sample:
                key, value = line.split("=", 1)
                key = key.strip()
                value = value.strip()

                if key == "!Sample_title":
                    current_sample["title"] = value

                elif key == "!Sample_source_name_ch1":
                    current_sample["source"] = value

                elif key.startswith(
                    "!Sample_characteristics_ch1"
                ):
                    current_sample["characteristics"].append(
                        value
                    )

                elif key == "!Sample_platform_id":
                    current_sample["platform"] = value

                elif key == "!Sample_supplementary_file":
                    current_sample["supplementary_files"].append(
                        value
                    )

    title = (series.get("!Series_title") or [""])[0]

    descriptions = (
        series.get("!Series_summary", [])
        + series.get("!Series_overall_design", [])
    )

    series_files = series.get(
        "!Series_supplementary_file", []
    )

    sample_files = [
        file
        for sample in samples
        for file in sample["supplementary_files"]
    ]

    all_files = list(dict.fromkeys(series_files + sample_files))

    sample_text = " ".join(
        [
            sample["title"]
            + " "
            + sample["source"]
            + " "
            + " ".join(sample["characteristics"])
            for sample in samples
        ]
    )

    evidence_text = " ".join(
        [title] + descriptions + [sample_text] + all_files
    ).lower()

    scrna_terms = [
        "single-cell",
        "single cell",
        "scrna-seq",
        "10x genomics",
        "10x chromium",
        "chromium",
        "drop-seq",
        "smart-seq2",
        "indrops",
        "cellranger",
        "umi count",
    ]

    evidence_terms = [
        term for term in scrna_terms
        if term in evidence_text
    ]

    file_formats = [
        ".h5ad", ".h5", ".h5seurat", ".rds",
        ".mtx", ".mtx.gz", ".loom",
        ".fastq", ".fastq.gz", ".bam",
        ".csv", ".tsv",
    ]

    detected_formats = sorted({
        extension
        for extension in file_formats
        if any(
            extension in file.lower()
            for file in all_files
        )
    })

    # Count distinct GSM sample records.
    sample_count = len({
        sample["gsm"] for sample in samples
    })

    # Only count patient IDs when an explicit identifier
    # is available in GSM characteristics.
    patient_ids = set()

    for sample in samples:
        for characteristic in sample["characteristics"]:
            key, sep, value = characteristic.partition(":")

            if sep and re.search(
                r"patient|donor|subject|individual",
                key,
                re.I,
            ):
                value = value.strip()

                if value and value.lower() not in {
                    "unknown", "na", "n/a", "not available"
                }:
                    patient_ids.add(value)

    patient_count = len(patient_ids) if patient_ids else None

    # File extensions are evidence, not proof of
    # successful matrix validation.
    matrix_formats = {
        ".h5ad", ".h5", ".h5seurat", ".rds",
        ".mtx", ".mtx.gz", ".loom"
    }

    matrix_evidence = sorted(
        set(detected_formats) & matrix_formats
    )

    if matrix_evidence and evidence_terms:
        status = "LIKELY"
    elif evidence_terms:
        status = "UNVERIFIED"
    else:
        status = "UNVERIFIED"

    return {
        "accession": accession,
        "title": title,
        "summary": descriptions,
        "sample_count": sample_count,
        "patient_count": patient_count,
        "samples": samples,
        "single_cell_evidence": evidence_terms,
        "single_cell_status": status,
        "detected_formats": detected_formats,
        "matrix_evidence": matrix_evidence,
        "supplementary_files": all_files,
        "geo_url": (
            "https://www.ncbi.nlm.nih.gov/geo/query/"
            f"acc.cgi?acc={accession}"
        ),
    }


def rank_study(study: dict, relevance_score: int = 0) -> dict:
    """Calculate a transparent preliminary study score.

    Args:
        study: GEO metadata dictionary.
        relevance_score: Biological relevance assessment
            from 0 to 25, supported by the research agent.
    """
    relevance_score = max(0, min(25, relevance_score))

    # Biological relevance
    score = relevance_score

    # Single-cell evidence: metadata evidence is not
    # equivalent to inspection of the actual matrix.
    if study.get("matrix_evidence") and study.get(
        "single_cell_evidence"
    ):
        score += 15
    elif study.get("single_cell_evidence"):
        score += 10

    # Patient/sample metadata
    if study.get("patient_count") is not None:
        score += 15
    elif study.get("sample_count", 0) > 0:
        score += 7

    # Sample count
    count = study.get("sample_count", 0)
    if count >= 20:
        score += 10
    elif count >= 10:
        score += 7
    elif count >= 5:
        score += 5
    elif count > 0:
        score += 2

    # Processed matrix availability
    if study.get("matrix_evidence"):
        score += 15
    elif study.get("detected_formats"):
        score += 5

    # Clinical metadata
    characteristics = " ".join(
        str(sample.get("characteristics", []))
        for sample in study.get("samples", [])
    ).lower()

    clinical_terms = [
        "stage", "grade", "survival",
        "response", "treatment", "subtype",
        "clinical", "diagnosis",
    ]

    if any(term in characteristics for term in clinical_terms):
        score += 10

    # Publication/provenance
    if study.get("publication"):
        score += 5

    study["score"] = min(score, 100)
    study["relevance_score"] = relevance_score

    return study


def save_catalog(studies: list[dict[str, Any]]) -> dict:
    """Export ranked GEO studies to CSV and JSON.

    Args:
        studies: List of scored study dictionaries.
    """
    studies = sorted(
        studies,
        key=lambda x: x.get("score", 0),
        reverse=True,
    )

    csv_path = OUTPUT_DIR / "study_catalog.csv"
    json_path = OUTPUT_DIR / "search_results.json"

    fields = [
        "rank", "accession", "title",
        "sample_count", "patient_count",
        "single_cell_status", "single_cell_evidence",
        "detected_formats", "score",
        "geo_url",
    ]

    with csv_path.open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(
            file, fieldnames=fields, extrasaction="ignore"
        )
        writer.writeheader()

        for rank, study in enumerate(studies, start=1):
            row = study.copy()
            row["rank"] = rank

            for key in [
                "single_cell_evidence",
                "detected_formats",
            ]:
                row[key] = "; ".join(row.get(key, []))

            writer.writerow(row)

    with json_path.open("w", encoding="utf-8") as file:
        json.dump(studies, file, indent=2, default=str)

    return {
        "study_count": len(studies),
        "csv": str(csv_path),
        "json": str(json_path),
    }
