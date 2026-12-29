# GEO Single-Cell RNA-seq Discovery Agent

An AI-powered bioinformatics research assistant for discovering, inspecting, evaluating, and prioritizing **NCBI Gene Expression Omnibus (GEO)** studies containing **single-cell RNA sequencing (scRNA-seq)** data.

Built with **Agno**, **Google Gemini**, and **Biopython Entrez**, this project combines specialized AI agent skills with programmatic GEO retrieval and metadata analysis to streamline the identification of publicly available single-cell transcriptomics datasets.

The application supports both a command-line workflow and an interactive **Streamlit web interface**, allowing researchers to explore GEO datasets using natural-language biological research questions.

### Application & Repository

- **Live Application (Posit Connect Cloud):** https://01a2c3c8-608a-ff64-c6f3-f461342853e4.share.connect.posit.cloud/
- **GitHub Repository:** https://github.com/ShiraliObul/GEO-Single-Cell-RNA-seq-Discovery-Agent

---

## Key Features

### 1. AI-Powered GEO Study Discovery

- Converts natural-language biological research questions into targeted NCBI GEO search queries.
- Searches GEO DataSets (`gds`) using NCBI Entrez.
- Retrieves candidate GEO Series (`GSE`) accessions.
- Extracts study titles, descriptions, organisms, platforms, and GEO accession links.
- Supports disease-specific, tissue-specific, and experimental-design-oriented searches.

### 2. Automated Single-Cell Evidence Inspection

Uses programmatic SOFT metadata retrieval and parsing to inspect GEO Series records.

- Downloads and parses `*_family.soft.gz` files directly from NCBI FTP.
- Extracts study descriptions and sample-level metadata.
- Identifies GSM sample counts and explicit patient/donor identifiers.
- Detects single-cell sequencing evidence through metadata keywords and platform descriptions.
- Identifies supplementary data formats, including:
  - `.h5ad`, `.h5`, `.h5seurat`, `.rds`
  - `.mtx`, `.mtx.gz`, `.loom`
  - `.fastq`, `.bam`
  - `.csv`, `.tsv`

### 3. Study Metadata Evaluation

Evaluates whether candidate studies contain metadata relevant to downstream bioinformatics analyses.

Assessment includes:

- Number of GEO samples (GSM records).
- Explicit patient/donor identifiers.
- Clinical metadata, including disease stage, grade, survival, treatment, and molecular subtype.
- Availability of processed expression matrices and supplementary files.
- Evidence supporting single-cell sequencing technologies, including 10x Chromium, Drop-seq, and Smart-seq2.

### 4. Transparent Study Ranking

Implements a preliminary 0–100 scoring framework to prioritize candidate studies.

The scoring framework considers:

| Evaluation Component | Maximum Score |
|---|---:|
| Biological relevance | 25 |
| Single-cell sequencing evidence | 20 |
| Patient/donor metadata | 15 |
| Sample count | 10 |
| Processed matrix availability | 15 |
| Clinical metadata | 10 |
| Publication status | 5 |
| **Total** | **100** |

Scores provide an initial prioritization framework rather than a validated measure of dataset quality. Researchers should independently verify study design, sample annotations, and data availability before downstream analysis.

### 5. Interactive Streamlit Application

The Streamlit interface provides:

- Natural-language research question input.
- Configurable candidate GEO study search limits.
- Optional streaming of agent responses.
- AI-generated study evaluation and research summaries.
- Interactive ranked study catalog.
- Raw JSON results viewer.
- CSV and JSON download functionality.

### 6. Structured Research Outputs

Exports search results into reusable formats:

- `study_catalog.csv` – Tabular catalog of prioritized GEO studies.
- `search_results.json` – Structured search results and evaluation information.

These outputs can support subsequent downstream workflows, including dataset selection, metadata harmonization, and single-cell RNA-seq analysis.

---

## Technology Stack

| Category | Technologies |
|---|---|
| AI Agent Framework | Agno |
| Large Language Model | Google Gemini |
| Programming Language | Python |
| GEO Data Retrieval | Biopython Entrez, NCBI GEO FTP |
| Metadata Processing | Python, Requests |
| Data Manipulation | Pandas, NumPy |
| Web Application | Streamlit |
| Configuration | python-dotenv |
| Agent Architecture | Specialized Markdown-based Agent Skills |

---

## Agent Architecture

The application uses an Agno-based agent architecture with specialized skills to organize the GEO discovery and evaluation process.

Rather than relying on a single general-purpose prompt, the agent follows a structured workflow guided by four domain-specific skills.

### Specialized Agent Skills

| Skill | File | Responsibility |
|---|---|---|
| GEO Search | `skills/geo-search/SKILL.md` | Translates biological questions into targeted GEO searches. |
| scRNA-seq Identification | `skills/scrna-identification/SKILL.md` | Evaluates evidence supporting single-cell sequencing. |
| Metadata Evaluation | `skills/metadata-evaluation/SKILL.md` | Assesses sample-level and clinical metadata. |
| Study Ranking | `skills/study-ranking/SKILL.md` | Prioritizes candidate studies using a preliminary scoring framework. |

### Workflow

1. **Research Question:** The researcher submits a biological question in natural language.
2. **GEO Discovery:** The agent identifies relevant GEO Series accessions using NCBI Entrez.
3. **Single-Cell Identification:** Candidate studies are inspected for scRNA-seq evidence.
4. **Metadata Evaluation:** SOFT metadata and supplementary files are examined.
5. **Study Ranking:** Candidate studies receive preliminary relevance and metadata scores.
6. **Catalog Generation:** Results are organized and exported into CSV and JSON formats.
7. **Researcher Review:** The prioritized catalog is presented through the Streamlit interface.

---

## Project Structure

```text
agno-geo-scrna/
│
├── main.py
│   └── Agno agent initialization and CLI entry point
│
├── streamlit_app.py
│   └── Interactive Streamlit web application
│
├── geo_tools.py
│   └── GEO search, SOFT parsing, scoring, and export tools
│
├── config.py
│   └── Environment variables and application configuration
│
├── requirements.txt
│   └── Python dependencies
│
├── .gitignore
│
├── skills/
│   ├── geo-search/
│   │   └── SKILL.md
│   │
│   ├── scrna-identification/
│   │   └── SKILL.md
│   │
│   ├── metadata-evaluation/
│   │   └── SKILL.md
│   │
│   └── study-ranking/
│       └── SKILL.md
│
└── output/
    ├── study_catalog.csv
    └── search_results.json
```

---

## Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/ShiraliObul/GEO-Single-Cell-RNA-seq-Discovery-Agent.git

cd GEO-Single-Cell-RNA-seq-Discovery-Agent
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv

# macOS / Linux
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```bash
GOOGLE_API_KEY=your_google_api_key
NCBI_EMAIL=your_email@example.com
NCBI_API_KEY=your_ncbi_api_key
OUTPUT_DIR=output
```

The NCBI API key is optional but can help increase Entrez request limits.

**Important:** Never commit `.env`, API keys, or other credentials to GitHub.

---

## Running the Application

### Option 1: Streamlit Web Application

Launch the interactive research application:

```bash
streamlit run streamlit_app.py
```

Open the local application in your browser:

```text
http://localhost:8501
```

### Option 2: Command-Line Interface

Run the GEO discovery agent directly from the terminal:

```bash
python main.py --question "Find human pancreatic cancer scRNA-seq GEO studies comparing tumor and normal tissue"
```

Another example:

```bash
python main.py --question "Find human NSCLC single-cell RNA-seq studies with treatment response and patient-level metadata"
```

---

## Example Research Questions

The agent is designed to support research-oriented GEO discovery questions, such as:

**Cancer and Tumor Microenvironment**

- Find human pancreatic cancer scRNA-seq studies comparing tumor and normal tissue.
- Identify NSCLC single-cell datasets containing tumor-infiltrating immune cells.
- Find colorectal cancer scRNA-seq studies with treatment-response information.

**Immuno-Oncology**

- Identify single-cell RNA-seq studies investigating CD8 T-cell exhaustion in human cancer.
- Find tumor scRNA-seq datasets with patient-level clinical annotations.
- Identify studies comparing immune-cell composition between responders and non-responders.

**Dataset Availability and Experimental Design**

- Find human tumor scRNA-seq datasets with processed expression matrices.
- Identify GEO studies containing multiple patient-derived samples.
- Find datasets with both tumor and adjacent normal tissue samples.

---

## Potential Applications

This project is intended to support the early stages of computational biology and bioinformatics research.

Potential downstream applications include:

- Single-cell RNA-seq dataset discovery and selection.
- Cancer-specific transcriptomic dataset curation.
- Tumor microenvironment and immune-cell characterization.
- Patient-level metadata assessment.
- Public dataset identification for biomarker discovery.
- Integration of public GEO datasets into downstream Seurat or Scanpy workflows.

---

## Limitations

- GEO metadata quality and completeness vary considerably between studies.
- Single-cell sequencing evidence is inferred from available descriptions, platforms, and supplementary file information.
- Patient/donor identifiers are counted only when explicitly identifiable in the available metadata.
- The preliminary ranking score does not replace manual evaluation of study design and biological suitability.
- Supplementary file detection does not guarantee that files are downloadable, complete, or directly compatible with downstream analysis pipelines.
- The application focuses on GEO Series discovery and metadata evaluation rather than performing complete downstream scRNA-seq preprocessing or differential expression analysis.

---

## Future Development

Potential directions for further development include:

- Integration of additional biomedical databases such as PubMed, SRA, and CellxGene.
- More comprehensive patient-level metadata harmonization.
- Improved evaluation of tumor-versus-normal experimental designs.
- Automated detection of processed single-cell expression matrices.
- Integration with downstream Seurat and Scanpy analysis workflows.
- More advanced dataset quality assessment and evidence-based ranking.
- Multi-agent collaboration for biological relevance assessment and dataset selection.

---

## Author

**Aobuli Xieraili (Shirali), PhD**

Bioinformatics Scientist | Computational Biology | AI-Driven Biomedical Data Discovery

GitHub: https://github.com/ShiraliObul

---

## Acknowledgments

- [NCBI Gene Expression Omnibus (GEO)](https://www.ncbi.nlm.nih.gov/geo/)
- [NCBI Entrez Programming Utilities](https://www.ncbi.nlm.nih.gov/books/NBK25501/)
- [Agno](https://www.agno.com/)
- [Google Gemini](https://ai.google.dev/)
- [Biopython](https://
