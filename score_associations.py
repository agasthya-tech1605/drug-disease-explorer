import sqlite3
from itertools import product
from collections import Counter

def load_entities_by_pmid(db_path="pubmed.db"):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT pmid, entity_text, entity_type FROM entities")
    rows = cursor.fetchall()
    conn.close()

    # Group entities by which abstract (pmid) they came from
    grouped = {}
    for pmid, text, etype in rows:
        grouped.setdefault(pmid, {"Chemical": set(), "Disease": set()})
        if etype in ("Chemical", "Disease"):
            grouped[pmid][etype].add(text.lower().strip())
    return grouped

def count_cooccurrences(grouped):
    pair_counts = Counter()
    pair_evidence = {}  # which PMIDs support each pair

    for pmid, entities in grouped.items():
        chemicals = entities["Chemical"]
        diseases = entities["Disease"]
        # product() gives every possible (drug, disease) combo in this one abstract
        for drug, disease in product(chemicals, diseases):
            pair = (drug, disease)
            pair_counts[pair] += 1
            pair_evidence.setdefault(pair, []).append(pmid)

    return pair_counts, pair_evidence

def save_scores(pair_counts, pair_evidence, db_path="pubmed.db"):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS associations (
            drug TEXT,
            disease TEXT,
            cooccurrence_count INTEGER,
            supporting_pmids TEXT
        )
    """)
    cursor.execute("DELETE FROM associations")  # clear old scores if rerunning

    for (drug, disease), count in pair_counts.items():
        pmids = ",".join(pair_evidence[(drug, disease)])
        cursor.execute(
            "INSERT INTO associations (drug, disease, cooccurrence_count, supporting_pmids) VALUES (?, ?, ?, ?)",
            (drug, disease, count, pmids)
        )
    conn.commit()
    conn.close()

if __name__ == "__main__":
    grouped = load_entities_by_pmid()
    print(f"Loaded entities from {len(grouped)} abstracts.")

    pair_counts, pair_evidence = count_cooccurrences(grouped)
    print(f"Found {len(pair_counts)} unique drug-disease pairs.")

    save_scores(pair_counts, pair_evidence)
    print("Saved association scores to pubmed.db")

    # Show the top 10 strongest associations right in the terminal
    top_pairs = pair_counts.most_common(10)
    print("\nTop associations:")
    for (drug, disease), count in top_pairs:
        print(f"  {drug} <-> {disease}: {count} abstracts")
