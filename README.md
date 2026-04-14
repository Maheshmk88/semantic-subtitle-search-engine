# Subtitle Semantic Search Engine

## Overview
This project implements a **semantic search engine for video subtitles**.
Instead of relying on keyword matching, the system retrieves subtitle segments based on **semantic similarity**, enabling more meaningful and context-aware search results.## Infrastructure

Due to the large size of the dataset (~19GB), the ingestion pipeline was executed on an Azure Ubuntu virtual machine. This enabled efficient processing, embedding generation, and storage in the vector database without local system limitations.

The system can be run locally with smaller datasets or scaled using cloud environments for large-scale data processing.

The project demonstrates an end-to-end pipeline including:
- Data ingestion from a SQLite subtitle database
- Text preprocessing
- Semantic embedding generation using SentenceTransformers
- Persistent vector storage using ChromaDB
- Interactive search interface built with Streamlit

---

## Dataset
- Source: OpenSubtitles subtitle database
- Format: SQLite database
- Table: `zipfiles`
- Fields:
  - `num` (primary key)
  - `name` (subtitle filename)
  - `content` (subtitle text as bytes)

---

## System Architecture

1. **Ingestion Pipeline**
   - Reads subtitle data from SQLite
   - Decodes and preprocesses subtitle text
   - Generates sentence embeddings using `all-MiniLM-L6-v2`
   - Stores embeddings in a persistent ChromaDB vector store

2. **Vector Database**
   - ChromaDB (PersistentClient)
   - Stores embeddings on disk for reuse across sessions

3. **Search Engine**
   - Encodes user queries into embeddings
   - Performs nearest-neighbor search in embedding space
   - Ranks results by semantic similarity

4. **User Interface**
   - Streamlit-based web application
   - Allows users to input queries and retrieve top-k relevant subtitle results

---


## Future Improvements

- **Audio-based Query Support**: As a future enhancement, the system 
  can be extended to support audio-based user queries by integrating 
  an Automatic Speech Recognition (ASR) model such as OpenAI Whisper. 
  In this design, an audio clip (e.g., a short dialogue from a movie 
  or TV show) would first be transcribed into text using Whisper, and 
  the resulting transcription would then be passed through the 
  existing semantic search pipeline. This approach enables multimodal 
  query support while keeping the core vector retrieval and ranking 
  logic unchanged.



## Project Structure

. ├── app.py # Streamlit UI
  ├── requirements.txt # Python dependencies 
  ├── src/
  │ └── ingest.py # Ingestion & embedding pipeline
  ├── data/   
  | └── eng_subtitles_database.db 
  ├── notebooks/ │
  |  └──subtitle_search_AZURE_VM_Ubuntu.ipynb
  └── README.md
