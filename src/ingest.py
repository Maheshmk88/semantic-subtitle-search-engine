# -*- coding: utf-8 -*-

import os
import sqlite3
import gzip
import zipfile
import io
import re

import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer

import os 
print("PYTHON CWD:", os.getcwd())
# -----------------------------
# CONFIG
# -----------------------------
DB_PATH = "data/eng_subtitles_database.db"
CHROMA_DIR ="/home/azureuser/subtitle_search/chroma_store"
COLLECTION_NAME = "subtitle_embeddings"
MODEL_NAME = "all-MiniLM-L6-v2"
BATCH_SIZE = 50

os.makedirs(CHROMA_DIR, exist_ok=True)

# -----------------------------
# HELPERS
# -----------------------------
def decode_bytes(raw):
    try:
        return gzip.decompress(raw).decode("utf-8", errors="ignore")
    except:
        pass

    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            text = ""
            for n in z.namelist():
                if n.lower().endswith((".srt", ".vtt", ".ass")):
                    text += z.read(n).decode("utf-8", errors="ignore")
            if text.strip():
                return text
    except:
        pass

    try:
        return raw.decode("utf-8", errors="ignore")
    except:
        return ""

def clean(text):
    text = re.sub(r"\d+\n\d{2}:\d{2}:\d{2}.*?\n", "", text)
    text = re.sub(r"<.*?>", "", text)
    return text.strip()

# -----------------------------
# LOAD MODEL
# -----------------------------
print("Loading embedding model...")
model = SentenceTransformer(MODEL_NAME)

# -----------------------------
# LOAD CHROMA
# -----------------------------

client = chromadb.PersistentClient(
   path=CHROMA_DIR


)

collection = client.get_or_create_collection(name=COLLECTION_NAME)

settings = client.get_settings()
print("CHROMA SETTINGS:", settings)
# -----------------------------
# LOAD SQLITE
# -----------------------------
conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

cur.execute("SELECT num, content FROM zipfiles LIMIT 1000")
rows = cur.fetchall()

print(f"Rows found: {len(rows)}")

# -----------------------------
# INGEST
# -----------------------------
docs, ids = [], []

for num, blob in rows:
    text = clean(decode_bytes(blob))
    if not text:
        continue

    docs.append(text)
    ids.append(str(num))

    if len(docs) >= BATCH_SIZE:
        embeddings = model.encode(docs).tolist()
        collection.add(
            documents=docs,
            ids=ids,
            embeddings=embeddings
        )
        docs, ids = [], []

# flush remainder
if docs:
    embeddings = model.encode(docs).tolist()
    collection.add(
        documents=docs,
        ids=ids,
        embeddings=embeddings
    )

print("INGESTION COMPLETE")
print("Total vectors:", collection.count())

conn.close()
