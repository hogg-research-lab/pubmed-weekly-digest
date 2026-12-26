import os
import xml.etree.ElementTree as ET
from dataclasses import dataclass

import requests

ENTREZ_EMAIL: str = os.environ["ENTREZ_EMAIL"]
NCBI_API_KEY: str = os.environ["NCBI_API_KEY"]

EUTILS_BASE: str = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
KEYWORDS: list[str] = [
    "pancreatoduodenectomy",
    "pancreaticoduodenectomy",
    "pancreatectomy",
]


@dataclass
class Article:
    pmid: str
    title: str
    abstract: str
    authors: list[str]
    journal: str
    tldr: str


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


def efetch(pmids: list[str]) -> list[Article]:
    if not pmids:
        return []
    resp = requests.post(
        url=f"{EUTILS_BASE}/efetch.fcgi",
        data=_params(id=",".join(pmids), retmode="xml"),
        timeout=60,
    )
    resp.raise_for_status()
    root = ET.fromstring(resp.content)
    articles: list[Article] = []
    for node in root.findall(".//PubmedArticle"):
        pmid = node.findtext(".//MedlineCitation/PMID", "")
        title_el = node.find(".//ArticleTitle")
        title = (
            "".join(title_el.itertext()).strip()
            if title_el is not None
            else ""
        )
        if title.startswith("[") and title.endswith("]."):
            title = title[1:-2] + "."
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
            Article(
                pmid=pmid,
                title=title,
                abstract=abstract,
                authors=authors,
                journal=node.findtext(".//Journal/Title", ""),
                tldr="",
            )
        )
    return articles


def pubmed_query() -> list[Article]:
    return efetch(esearch())


# if __name__ == "__main__":
#     with open("test.txt", "w", encoding="utf-8") as f:
#         for article in pubmed_query():
#             print(article, file=f)
#             print(file=f)
