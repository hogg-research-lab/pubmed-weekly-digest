from datetime import date

from config import GITHUB_URL, MODEL, Article


def email_text(articles: list[Article]) -> str:
    lines = [
        "PubMed Weekly Digest",
        date.today().strftime("%B %d, %Y"),
        "---",
        "",
    ]
    if not articles:
        lines += ["No new articles this week.", ""]
    for index, article in enumerate(articles, start=1):
        lines += [
            f"{index}. {article.title}",
            ", ".join(article.authors),
            article.journal,
            f"https://pubmed.ncbi.nlm.nih.gov/{article.pmid}/",
            f"TL;DR: {article.tldr}",
            "",
        ]
    lines += [
        "---",
        f"Brought to you by Dung Nguyen and {MODEL}.",
        f"Source code: {GITHUB_URL}",
    ]
    return "\n".join(lines)
