---
name: study-ranking
description: Rank GEO single-cell datasets according to biological relevance and usability.
---

# Study Ranking

Score candidate studies from 0 to 100.

## Scoring

Biological relevance: 25
Single-cell evidence: 20
Patient and sample metadata: 15
Sample size: 10
Processed data availability: 15
Clinical metadata: 10
Publication provenance: 5

## Rules

- Score only supported evidence.
- Missing information receives no credit
  for that criterion.
- Do not invent patient counts.
- Do not equate cell numbers with sample size.
- Explain the score for every study.
- Keep component scores visible.

## Output

Return a ranked catalog with:

GSE
Title
Disease
Organism
Tissue
Technology
Patient count
Sample count
Cell count
Data format
Evidence status
Total score
Limitations
GEO URL

