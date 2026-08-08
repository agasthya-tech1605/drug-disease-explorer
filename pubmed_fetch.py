import requests
import sqlite3
import xml.etree.ElementTree as ET

def search_pubmed(term, max_results=50):
    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
    params = {"db": "pubmed", "term": term, "retmax": max_results, "retmode": "json"}
    response = requests.get(url, params=params)
    data = response.json()
    return data["esearchresult"]["idlist"]

def fetch_abstracts(pmid_list):
    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
    params = {"db": "pubmed", "id": ",".join(pmid_list), "rettype": "abstract", "retmode": "xml"}
    response = requests.get(url, params=params)
    root = ET.fromstring(response.text)

    articles = []
    for article in root.findall(".//PubmedArticle"):
        pmid = article.findtext(".//PMID")
        title = article.findtext(".//ArticleTitle")
        parts = article.findall(".//AbstractText")
        abstract = " ".join(p.text for p in parts if p.text)
        articles.append((pmid, title, abstract))
    return articles

def save_to_db(articles, search_term, db_path="pubmed.db"):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS abstracts (
            pmid TEXT PRIMARY KEY,
            title TEXT,
            abstract TEXT,
            search_term TEXT
        )
    """)
    for pmid, title, abstract in articles:
        cursor.execute(
            "INSERT OR IGNORE INTO abstracts (pmid, title, abstract, search_term) VALUES (?, ?, ?, ?)",
            (pmid, title, abstract, search_term)
        )
    conn.commit()
    conn.close()

if __name__ == "__main__":
    term = "type 2 diabetes AND drug therapy"
    pmids = search_pubmed(term)
    print(f"Found {len(pmids)} articles.")
    articles = fetch_abstracts(pmids)
    save_to_db(articles, term)
    print(f"Saved {len(articles)} articles to pubmed.db")

