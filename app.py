# -*- coding: utf-8 -*-

import streamlit as st
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer

CHROMA_DIR = "/home/azureuser/subtitle_search/chroma_store"
COLLECTION_NAME = "subtitle_embeddings"
MODEL_NAME = "all-MiniLM-L6-v2"

@st.cache_resource
def load_model():
    return SentenceTransformer(MODEL_NAME)

@st.cache_resource
def load_collection():

    client = chromadb.PersistentClient(
       path=CHROMA_DIR

    )
    return client.get_or_create_collection(
       name=COLLECTION_NAME
    )

model = load_model()
collection = load_collection()

st.title("Subtitle Semantic Search")
st.write(f"Total vectors in DB: **{collection.count()}**")

query = st.text_input("Enter your search query:")
top_k = st.slider("Number of results", 1, 10, 5)

if st.button("Search") and query.strip():
    with st.spinner("Searching subtitles..."):
        query_embedding = model.encode(query).tolist()
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )

    st.subheader("Results")
    for i, doc in enumerate(results["documents"][0]):
        st.markdown(f"**Result {i+1}:**")
        st.write(doc[:500] + "...")
