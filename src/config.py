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
EMAIL_SENDER: str = os.environ["EMAIL_SENDER"]
EMAIL_RECEIVER: str = os.environ["EMAIL_RECEIVER"]
EMAIL_PASSWORD: str = os.environ["EMAIL_PASSWORD"]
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

# Email Settings
SMTP_HOST: str = "smtp.gmail.com"
SMTP_PORT: int = 465

# GitHub Repository
GITHUB_URL: str = "https://github.com/hogg-research-lab/pubmed-weekly-digest"
