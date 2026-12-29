---
name: scrna-identification
description: Verify whether GEO studies contain genuine single-cell RNA sequencing data.
---

# Single-cell Identification

Determine whether each candidate is genuinely
a single-cell RNA-seq study.

## Look for

- 10x Chromium
- UMI count matrices
- Cell barcodes
- Gene-by-cell matrices
- Feature-barcode matrices
- CellRanger output
- Smart-seq2
- Drop-seq
- H5AD
- Matrix Market files
- Seurat RDS objects

## Evidence classification

VERIFIED:
Actual single-cell matrix or sequencing evidence
has been inspected.

LIKELY:
Multiple independent metadata fields support
a single-cell experiment, but the data files
have not been validated.

UNVERIFIED:
Only title or abstract evidence is available.

REJECT:
Evidence indicates bulk RNA-seq or another
incompatible assay.

Do not assume that spatial transcriptomics
is equivalent to scRNA-seq.

