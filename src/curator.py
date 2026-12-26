import os

import requests
from pydantic import BaseModel

from fetcher import Article, pubmed_query

NVIDIA_API_KEY: str = os.environ["NVIDIA_API_KEY"]

INVOKE_URL: str = "https://integrate.api.nvidia.com/v1/chat/completions"
MODEL: str = 'qwen/qwen4-35b-a3b'
TOP_N: int = 7
SELECT_PROMPT: str = (
    "You are a research assistant for a hepato-pancreato-biliary robotic surgery lab. "
    f"From the articles provided, select the {TOP_N} most important and relevant "
    "to robotic surgery research, clinical practice, and education. "
    "Prefer original clinical research, trials, large cohorts and meta-analyses "
    "over case reports and commentaries. "
    'Reply only with JSON: {"pmids": ["<pmid>", ...]}, most important first.'
)
SUMMARY_PROMPT: str = (
    "You are a research assistant for a hepato-pancreato-biliary robotic surgery lab. "
    "Write a 1-2 sentence TL;DR summary of the article for surgeons: "
    "the question, the key finding with numbers where available, and why it matters. "
    "Use only information from the article. Reply with the summary only. "
    "Plain text only: no Markdown, no headings, no labels. "
)


class Selection(BaseModel):
    pmids: list[str]


def _format(article: Article) -> str:
    return (
        f"PMID: {article.pmid}\n"
        f"Title: {article.title}\n"
        f"Journal: {article.journal}\n"
        f"Abstract: {article.abstract}"
    )


def select_articles(articles: list[Article]) -> list[Article]:
    if len(articles) <= TOP_N:
        return articles
    resp = requests.post(
        url=INVOKE_URL,
        headers={
            "Authorization": f"Bearer {NVIDIA_API_KEY}",
            "Accept": "application/json",
        },
        json={
            "model": MODEL,
            "messages": [
                {"role": "system", "content": SELECT_PROMPT},
                {"role": "user", "content": "\n\n".join(_format(a) for a in articles)},
            ],
            "temperature": 0.1,
            "response_format": {
                "type": "json_schema",
                "json_schema": {
                    "name": "selection",
                    "schema": Selection.model_json_schema(),
                },
            },
        },
        timeout=180,
    )
    # print(resp.status_code, resp.text)
    resp.raise_for_status()
    content = resp.json()["choices"][0]["message"]["content"]
    selection = Selection.model_validate_json(content)
    by_pmid = {a.pmid: a for a in articles}
    return [by_pmid[p] for p in selection.pmids if p in by_pmid][:TOP_N]


def summarize(article: Article) -> str:
    if not article.abstract:
        return "No abstract available."
    resp = requests.post(
        url=INVOKE_URL,
        headers={
            "Authorization": f"Bearer {NVIDIA_API_KEY}",
            "Accept": "application/json",
        },
        json={
            "model": MODEL,
            "messages": [
                {"role": "system", "content": SUMMARY_PROMPT},
                {"role": "user", "content": _format(article)},
            ],
            "temperature": 0.1,
            "max_tokens": 256,
            "chat_template_kwargs": {
                "enable_thinking": False
            },
        },
        timeout=180,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"].strip()


def curate() -> list[Article]:
    selected = select_articles(pubmed_query())
    for article in selected:
        article.tldr = summarize(article)
    return selected


# if __name__ == "__main__":
#     with open("test.txt", "w", encoding="utf-8") as f:
#         for article in curate():
#             print(article.title, file=f)
#             print(article.tldr, file=f)
#             print(file=f)
