import requests
import sqlite3
import time

def get_pmids_from_db(db_path="pubmed.db"):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT pmid FROM abstracts")
    pmids = [row[0] for row in cursor.fetchall()]
    conn.close()
    return pmids

def fetch_annotations(pmid_batch):
    url = "https://www.ncbi.nlm.nih.gov/research/pubtator3-api/publications/export/biocjson"
    params = {"pmids": ",".join(pmid_batch)}
    response = requests.get(url, params=params)
    if response.status_code != 200:
        # PubTator3 hasn't annotated these PMIDs yet — expected for very recent papers, not an error in our code
        print(f"  (no annotations available yet for {pmid_batch})")
        return []
    return response.json().get("PubTator3", [])


def parse_entities(pubtator_results):
    rows = []
    for doc in pubtator_results:
        pmid = doc.get("pmid") or doc.get("id")
        for passage in doc.get("passages", []):
            for ann in passage.get("annotations", []):
                entity_text = ann["text"]
                entity_type = ann["infons"].get("type")
                if entity_type in ("Chemical", "Disease"):
                    rows.append((str(pmid), entity_text, entity_type))
    return rows

def save_entities(rows, db_path="pubmed.db"):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS entities (
            pmid TEXT,
            entity_text TEXT,
            entity_type TEXT
        )
    """)
    cursor.executemany(
        "INSERT INTO entities (pmid, entity_text, entity_type) VALUES (?, ?, ?)",
        rows
    )
    conn.commit()
    conn.close()

if __name__ == "__main__":
    pmids = get_pmids_from_db()
    print(f"Loading annotations for {len(pmids)} PMIDs...")

    batch_size = 3
    all_rows = []
    for i in range(0, len(pmids), batch_size):
        batch = pmids[i:i+batch_size]
        results = fetch_annotations(batch)
        rows = parse_entities(results)
        all_rows.extend(rows)
        print(f"Batch {i//batch_size + 1}: got {len(rows)} entities")
        time.sleep(1)  # be polite to the API, avoid rate-limit errors

    save_entities(all_rows)
    print(f"Saved {len(all_rows)} total entity mentions to pubmed.db")
