from curator import llm_curation
from fetcher import pubmed_query
from formatter import email_text
from sender import newsletter

if __name__ == "__main__":
    query = pubmed_query()
    selected = llm_curation(query)
    body = email_text(selected)
    newsletter(body)
