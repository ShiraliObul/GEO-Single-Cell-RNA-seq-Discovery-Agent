# GEO Single-Cell RNA-seq Discovery Agent

An AI-powered agent for discovering, evaluating, and ranking Gene Expression Omnibus (GEO) studies with single-cell RNA sequencing (scRNA-seq) data.

## Project Structure

The project is organized into Python modules, specialized agent skills, and output directories.

```text
agno-geo-scrna/
│
├── main.py                       # Main agent entry point
├── geo_tools.py                  # GEO search and data retrieval tools
├── config.py                     # Configuration and environment settings
├── requirements.txt              # Python dependencies
│
├── skills/                       # Specialized agent skills
│   │
│   ├── geo-search/
│   │   └── SKILL.md              # GEO study discovery and search
│   │
│   ├── scrna-identification/
│   │   └── SKILL.md              # Identification of scRNA-seq studies
│   │
│   ├── metadata-evaluation/
│   │   └── SKILL.md              # Study metadata assessment
│   │
│   └── study-ranking/
│       └── SKILL.md              # Study evaluation and prioritization
│
└── output/                       # Generated search results
    ├── study_catalog.csv         # Catalog of identified GEO studies
    └── search_results.json       # Structured search results
```

## Directory Overview

| Component | Description |
|---|---|
| `main.py` | Initializes and runs the GEO discovery agent. |
| `geo_tools.py` | Provides tools for searching and retrieving GEO study information. |
| `config.py` | Manages application configuration and environment variables. |
| `requirements.txt` | Lists required Python packages. |
| `skills/` | Contains specialized instructions that guide the agent through different discovery and evaluation tasks. |
| `output/` | Stores generated study catalogs and search results. |

## Agent Skills

The agent uses four specialized skills to organize the discovery workflow:

1. **GEO Search** – Searches GEO for relevant transcriptomic studies.
2. **scRNA-seq Identification** – Identifies studies containing single-cell RNA-seq data.
3. **Metadata Evaluation** – Assesses study metadata, experimental design, and data availability.
4. **Study Ranking** – Prioritizes studies based on their relevance and suitability.

## Output Files

- `study_catalog.csv`: Tabular catalog of identified GEO studies.
- `search_results.json`: Structured results from the GEO discovery workflow.

