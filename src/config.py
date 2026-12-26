import os
from dataclasses import dataclass


@dataclass
class Article:
    pmid: str
    title: str
    abstract: str
    authors: list[str]
    journal: str
    tldr: str


# Secrets (from GitHub Secrets / env)
ENTREZ_EMAIL: str = os.environ["ENTREZ_EMAIL"]
NCBI_API_KEY: str = os.getenv("NCBI_API_KEY")
NVIDIA_API_KEY: str = os.environ["NVIDIA_API_KEY"]

# PubMed Settings
EUTILS_URL: str = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
TOOL_NAME: str = "pubmed-weekly-digest"
KEYWORDS: list[str] = [
    "pancreatoduodenectomy",
    "pancreaticoduodenectomy",
    "pancreatectomy",
]

# LLM Settings
NVIDIA_URL: str = "https://integrate.api.nvidia.com/v1/chat/completions"
MODEL: str = "qwen/qwen4-35b-a3b"
TOP_N: int = 7
