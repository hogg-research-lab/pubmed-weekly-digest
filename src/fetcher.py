import os
from typing import Any

import requests

ENTREZ_EMAIL: str = os.environ["ENTREZ_EMAIL"]
NCBI_API_KEY: str = os.environ["NCBI_API_KEY"]

EUTILS_BASE: str = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
KEYWORDS: list[str] = ["robotic surgery", "pancreas"]

def _params(**extra: Any) -> dict[str, Any]:
    params: dict[str, Any] = {
        "db": "pubmed",
        "email": ENTREZ_EMAIL,
        "api_key": NCBI_API_KEY,
        "tool": "pubmed-weekly-digest",
    }
    params.update(extra)
    return params

def esearch(days: int = 7) -> list[str]:
    query = " AND ".join(f'"{k}"[tiab]' for k in KEYWORDS)
    resp = requests.get(
        url=f"{EUTILS_BASE}/esearch.fcgi",
        params=_params(
            term=query,
            reldate=days,
            datetype="edat",
            retmax=10,
            retmode="json",
        ),
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()["esearchresult"]["idlist"]
