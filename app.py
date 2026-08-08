import streamlit as st
import sqlite3
import pandas as pd

st.set_page_config(page_title="Drug-Disease Association Explorer", layout="wide")
st.title("Drug-Disease Association Explorer")
st.caption("Mined from PubMed abstracts using PubTator3 entity tagging")

def load_associations(db_path="pubmed.db"):
    conn = sqlite3.connect(db_path)
    df = pd.read_sql_query("SELECT * FROM associations ORDER BY cooccurrence_count DESC", conn)
    conn.close()
    return df

df = load_associations()

search_mode = st.radio("Search by:", ["Disease", "Drug"], horizontal=True)

if search_mode == "Disease":
    options = sorted(df["disease"].unique())
    selected = st.selectbox("Choose a disease", options)
    results = df[df["disease"] == selected].sort_values("cooccurrence_count", ascending=False)
    st.subheader(f"Drugs associated with: {selected}")
else:
    options = sorted(df["drug"].unique())
    selected = st.selectbox("Choose a drug", options)
    results = df[df["drug"] == selected].sort_values("cooccurrence_count", ascending=False)
    st.subheader(f"Diseases associated with: {selected}")

st.bar_chart(results.set_index("drug" if search_mode == "Disease" else "disease")["cooccurrence_count"])

st.write("### Details")
for _, row in results.iterrows():
    with st.expander(f"{row['drug']} <-> {row['disease']} — {row['cooccurrence_count']} abstract(s)"):
        pmids = row["supporting_pmids"].split(",")
        st.write("Supporting PubMed articles:")
        for pmid in pmids:
            st.markdown(f"- [PMID {pmid}](https://pubmed.ncbi.nlm.nih.gov/{pmid}/)")
