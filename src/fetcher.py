import os
import xml.etree.ElementTree as ET
from typing import Any

import requests

ENTREZ_EMAIL: str = os.environ["ENTREZ_EMAIL"]
NCBI_API_KEY: str = os.environ["NCBI_API_KEY"]

EUTILS_BASE: str = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
KEYWORDS: list[str] = [
    "pancreatoduodenectomy",
    "pancreaticoduodenectomy",
    "pancreatectomy",
]


def _params(**extra: str | int) -> dict[str, str | int]:
    params: dict[str, str | int] = {
        "db": "pubmed",
        "email": ENTREZ_EMAIL,
        "api_key": NCBI_API_KEY,
        "tool": "pubmed-weekly-digest",
    }
    params.update(extra)
    return params


def esearch(days: int = 7) -> list[str]:
    query = " OR ".join(f'"{k}"[tiab]' for k in KEYWORDS)
    resp = requests.get(
        url=f"{EUTILS_BASE}/esearch.fcgi",
        params=_params(
            term=query,
            reldate=days,
            datetype="edat",
            retmax=100,
            retmode="json",
        ),
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()["esearchresult"]["idlist"]


def efetch(pmids: list[str]) -> list[dict[str, Any]]:
    if not pmids:
        return []
    resp = requests.post(
        url=f"{EUTILS_BASE}/efetch.fcgi",
        data=_params(id=",".join(pmids), retmode="xml"),
        timeout=60,
    )
    resp.raise_for_status()
    root = ET.fromstring(resp.content)
    articles: list[dict[str, Any]] = []
    for node in root.findall(".//PubmedArticle"):
        pmid = node.findtext(".//MedlineCitation/PMID", "")
        title = node.find(".//ArticleTitle")
        abstract = "\n".join(
            f"{p.get('Label')}: {''.join(p.itertext()).strip()}"
            if p.get("Label")
            else "".join(p.itertext()).strip()
            for p in node.findall(".//Abstract/AbstractText")
        )
        authors = [
            f"{a.findtext('LastName')} {a.findtext('Initials', '')}".strip()
            for a in node.findall(".//AuthorList/Author")
            if a.findtext("LastName")
        ]
        articles.append(
            {
                "pmid": pmid,
                "title": "".join(title.itertext()).strip()
                if title is not None
                else "",
                "abstract": abstract,
                "authors": authors,
                "journal": node.findtext(".//Journal/Title", ""),
                "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
            }
        )
    return articles
