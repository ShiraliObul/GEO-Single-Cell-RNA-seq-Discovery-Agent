---
name: metadata-evaluation
description: Evaluate GEO study design and single-cell sample-level metadata.
---

# Metadata Evaluation

Extract study and sample characteristics.

## Study level

- GSE accession
- Study title
- Organism
- Disease
- Tissue
- Study design
- Publication
- Sequencing platform

## Sample level

- GSM accession
- Sample title
- Patient identifier
- Tissue source
- Disease status
- Treatment condition
- Biological replicate
- Cell population

## Data availability

Identify:

- FASTQ
- SRA
- MTX
- H5AD
- H5
- RDS
- LOOM
- CSV
- TSV

## Scientific cautions

A sequencing run is not necessarily a sample.
A sample is not necessarily a patient.
A patient may contribute multiple samples.
A cell is not an independent patient replicate.

If patient count cannot be verified,
report it as unknown.
