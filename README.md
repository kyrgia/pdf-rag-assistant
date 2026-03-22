# PDF RAG Assistant

A Python-based PDF question-answering application built with **Streamlit** and the **OpenAI API**.  
The app allows users to upload PDF files, index them into a vector store, ask natural-language questions, and receive grounded answers supported by retrieved evidence chunks from the document.

---

## Features

- Upload one or more PDF files
- Index uploaded PDFs into an OpenAI vector store
- Ask natural-language questions about the uploaded documents
- Generate grounded answers based on retrieved document content
- Display the top retrieved evidence chunks used for answering
- Show source file names above the answer
- Reset the session and start over with a new document set

---

## How It Works

This project uses a **Retrieval-Augmented Generation (RAG)** workflow:

1. The user uploads PDF documents
2. The app saves the files locally
3. The files are uploaded to OpenAI
4. A vector store is created and the PDFs are indexed
5. When the user asks a question, the app retrieves the most relevant text chunks
6. The model generates an answer based on the retrieved evidence
7. The app shows both the final answer and the supporting evidence

---

## Screenshots

### Home screen
![Home screen](assets/image.png)

### Answer view
![Answer view](assets/image-1.png)

### Retrieved evidence
![Retrieved evidence](assets/image-2.png)

---

## Tech Stack

- **Python**
- **Streamlit**
- **OpenAI API**
- **Vector Stores**
- **File Search**
- **python-dotenv**
- **pandas**

---

## Project Structure

```text
pdf-rag-app/
├── app.py
├── requirements.txt
├── .env
├── README.md
├── data/
│   ├── uploads/
│   └── eval/
└── src/
    ├── openai_client.py
    ├── config.py
    ├── prompts.py
    ├── ingest.py
    ├── ask.py
    ├── helpers.py
    └── eval.py