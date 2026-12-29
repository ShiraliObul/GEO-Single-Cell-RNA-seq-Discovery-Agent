
import argparse
from dotenv import load_dotenv

load_dotenv()
from pathlib import Path

from agno.agent import Agent
from agno.models.google import Gemini
from agno.skills import Skills, LocalSkills

from config import SKILLS_DIR

from geo_tools import (
    search_geo_studies,
    inspect_geo_series,
    rank_study,
    save_catalog,
)


def build_agent():

    # Load research skills
    skills = Skills(
        loaders=[
            LocalSkills(str(SKILLS_DIR))
        ]
    )

    # Initialize GEO discovery agent
    agent = Agent(
        name="GEO Single-Cell Discovery Agent",

        model=Gemini(
            id="gemini-3.5-flash-lite"
        ),

        skills=skills,

        tools=[
            search_geo_studies,
            inspect_geo_series,
            rank_study,
            save_catalog,
        ],

        instructions=[
            """
            You are a computational biology research
            assistant specializing in single-cell
            RNA-seq GEO dataset discovery.

            Follow the four research skills.

            RESEARCH WORKFLOW:

            1. Understand the disease, tissue,
               organism and comparison groups.

            2. Construct at least three different
               Entrez GEO search queries.

            3. Search GEO using search_geo_studies.

            4. Deduplicate GSE accessions.

            5. Select up to 10 relevant candidates
               for detailed metadata inspection.

            6. Inspect each selected study using
               inspect_geo_series.

            7. Determine whether single-cell evidence
               is present.

            8. Evaluate biological relevance from
               the actual research question.

            9. Use rank_study for transparent scoring.
               Do not invent missing information.

            10. Sort studies by score and export
                using save_catalog.

            SCIENTIFIC RULES:

            - Never confuse bulk RNA-seq and scRNA-seq.
            - Never equate cells with patients.
            - Never equate SRR runs with biological samples.
            - Do not assume a file extension proves
              matrix validity.
            - Report unknown cell counts as unknown.
            - Do not claim patient-level metadata
              is available without evidence.
            - Separate verified and unverified evidence.

            DATA QUALITY:

            - Preserve original GEO accession numbers.
            - Distinguish GSE, GSM, SRX and SRR identifiers.
            - Verify technology using study metadata,
              supplementary files and experimental design.
            - Distinguish tumor and normal samples.
            - Do not assume that a study contains
              normal tissue simply because its title
              mentions cancer.
            - Report missing metadata explicitly.

            OUTPUT:

            Return a ranked table with:

            GSE
            Title
            Organism
            Disease
            Tissue
            Technology
            Sample count
            Patient count
            Cell count
            Available formats
            Score
            Evidence status
            GEO URL

            Explain the main limitations of each study.

            Prioritize experimentally verified
            single-cell studies over title-based matches.

            Never fabricate GEO accessions,
            metadata or experimental evidence.
            """
        ],

        markdown=True,
    )

    return agent


def main():

    parser = argparse.ArgumentParser(
        description="Agno GEO Single-Cell Discovery Agent"
    )

    parser.add_argument(
        "--question",
        type=str,
        default=(
            "Find human colorectal cancer "
            "single-cell RNA-seq GEO studies "
            "comparing tumor and normal tissue."
        ),
        help="Biological research question",
    )

    args = parser.parse_args()

    print("\nInitializing GEO Single-Cell Discovery Agent...\n")

    agent = build_agent()

    print("Agent initialized successfully.")
    print(f"\nResearch question: {args.question}\n")

    agent.print_response(
        args.question,
        stream=True,
    )


if __name__ == "__main__":
    main()
