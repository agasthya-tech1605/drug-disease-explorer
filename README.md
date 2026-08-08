# Drug-Disease Association Explorer

A pipeline that mines PubMed abstracts for drug-disease co-mentions, extracts biomedical entities using NLP, and scores associations by co-occurrence — surfaced through an interactive Streamlit app.

**Live app:** https://drug-disease-explorer-7wgrvge8djunvearwzuwlt.streamlit.app

## What it does

1. Pulls PubMed abstracts via NCBI's E-utilities API for a given search term
2. Extracts drug (Chemical) and Disease entities from each abstract using PubTator3's biomedical NLP tagging
3. Counts how often each drug-disease pair co-occurs across abstracts as a simple association signal
4. Presents results in a searchable app — pick a disease to see associated drugs (or vice versa), with links back to the supporting PubMed articles

This is a simplified version of **literature-based discovery**, a technique used in biomedical research to surface candidate drug-disease relationships from published text at scale.

## Tech stack

- **Data source:** NCBI E-utilities API (PubMed)
- **Entity extraction:** PubTator3 API
- **Database:** SQLite
- **Scoring:** Co-occurrence counting (Python)
- **Interface:** Streamlit
- **Deployment:** Streamlit Community Cloud

## How it works (pipeline)
pubmed_fetch.py       → pulls abstracts, saves to pubmed.db
extract_entities.py   → tags drugs/diseases in each abstract via PubTator3
score_associations.py → counts co-occurring drug-disease pairs
app.py                → interactive Streamlit interface


## Running it locally

```bash
pip3 install -r requirements.txt
python3 pubmed_fetch.py
python3 extract_entities.py
python3 score_associations.py
python3 -m streamlit run app.py
