import os
import streamlit as st
from src.config import APP_TITLE
from src.ingest import (
    create_vector_store,
    upload_file,
    add_file_to_vector_store,
    wait_for_vector_store_ready,
)
from src.ask import ask_question, search_evidence
from src.helpers import get_response_text

st.set_page_config(
    page_title=APP_TITLE,
    page_icon="📄",
    layout="wide"
)

st.markdown("""
<style>
.block-container {
    max-width: 1150px;
    padding-top: 3.5rem;
    padding-bottom: 2rem;
}

.hero-title {
    font-size: 3rem;
    font-weight: 700;
    margin-bottom: 0.35rem;
}

.hero-subtitle {
    color: #a0a7b4;
    font-size: 1rem;
    line-height: 1.5;
    margin-bottom: 0.2rem;
}

.section-heading {
    font-size: 1.25rem;
    font-weight: 700;
    margin-bottom: 0.5rem;
}

.muted-text {
    color: #a0a7b4;
    font-size: 0.95rem;
}

.answer-box {
    padding: 1rem 1.1rem;
    border: 1px solid rgba(255,255,255,0.10);
    border-radius: 16px;
    background: rgba(255,255,255,0.03);
    line-height: 1.7;
    margin-top: 0.5rem;
    margin-bottom: 1rem;
}

.evidence-box {
    padding: 0.95rem 1rem;
    border: 1px solid rgba(255,255,255,0.10);
    border-radius: 14px;
    background: rgba(255,255,255,0.02);
    margin-bottom: 0.8rem;
}

.file-pill {
    display: inline-block;
    padding: 0.35rem 0.7rem;
    margin: 0.2rem 0.35rem 0.2rem 0;
    border-radius: 999px;
    border: 1px solid rgba(255,255,255,0.12);
    background: rgba(255,255,255,0.03);
    font-size: 0.92rem;
}

div[data-testid="stButton"] > button {
    border-radius: 12px;
    font-weight: 600;
}
</style>
""", unsafe_allow_html=True)

upload_folder = "data/uploads"
os.makedirs(upload_folder, exist_ok=True)

if "vector_store_id" not in st.session_state:
    st.session_state.vector_store_id = None
if "last_uploaded_filenames" not in st.session_state:
    st.session_state.last_uploaded_filenames = []
if "question_input" not in st.session_state:
    st.session_state.question_input = ""
if "last_answer" not in st.session_state:
    st.session_state.last_answer = None
if "last_evidence" not in st.session_state:
    st.session_state.last_evidence = None

# Header
with st.container(border=True):
    st.markdown('<div class="hero-title">📄 PDF RAG Assistant</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="hero-subtitle">Upload PDF documents, index them into a vector store, ask natural-language questions, and inspect the retrieved evidence behind each answer.</div>',
        unsafe_allow_html=True
    )

st.write("")

# Top status row
status_col, reset_col = st.columns([4, 1])

with status_col:
    if st.session_state.vector_store_id:
        st.success("Documents are indexed and ready for questions.")
    else:
        st.info("Upload at least one PDF and click Index PDFs to begin.")

with reset_col:
    if st.button("Reset app", use_container_width=True):
        st.session_state.vector_store_id = None
        st.session_state.last_uploaded_filenames = []
        st.session_state.question_input = ""
        st.session_state.last_answer = None
        st.session_state.last_evidence = None
        st.rerun()

# Summary row
summary_col1, summary_col2 = st.columns([1, 3])

with summary_col1:
    with st.container(border=True):
        st.markdown("**Uploaded files**")
        st.write(len(st.session_state.last_uploaded_filenames))

with summary_col2:
    with st.container(border=True):
        st.markdown("**Current files**")
        if st.session_state.last_uploaded_filenames:
            pills_html = "".join(
                [f'<span class="file-pill">{name}</span>' for name in st.session_state.last_uploaded_filenames]
            )
            st.markdown(pills_html, unsafe_allow_html=True)
        else:
            st.markdown('<div class="muted-text">No files uploaded yet.</div>', unsafe_allow_html=True)

st.write("")

left_col, right_col = st.columns([1, 1], gap="large")
saved_file_paths = []

with left_col:
    with st.container(border=True):
        st.markdown('<div class="section-heading">1. Upload and index PDFs</div>', unsafe_allow_html=True)

        uploaded_files = st.file_uploader(
            "Select one or more PDF files",
            type=["pdf"],
            accept_multiple_files=True
        )

        if uploaded_files:
            st.session_state.last_uploaded_filenames = [file.name for file in uploaded_files]

            st.markdown('<div class="muted-text">Uploaded file list</div>', unsafe_allow_html=True)
            pills_html = ""
            for uploaded_file in uploaded_files:
                file_path = os.path.join(upload_folder, uploaded_file.name)

                with open(file_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())

                saved_file_paths.append(file_path)
                pills_html += f'<span class="file-pill">{uploaded_file.name}</span>'

            st.markdown(pills_html, unsafe_allow_html=True)

        st.write("")
        if st.button("Index PDFs", use_container_width=True):
            if not saved_file_paths:
                st.warning("Please upload at least one PDF first.")
            else:
                try:
                    with st.spinner("Creating vector store and indexing PDFs..."):
                        vector_store = create_vector_store("pdf-rag-store")

                        for file_path in saved_file_paths:
                            uploaded = upload_file(file_path)
                            add_file_to_vector_store(vector_store.id, uploaded.id)

                        wait_for_vector_store_ready(vector_store.id)
                        st.session_state.vector_store_id = vector_store.id

                    st.success("PDFs indexed successfully.")
                    st.caption(f"Vector store ID: {vector_store.id}")

                except Exception as e:
                    st.error(f"An error occurred: {e}")

with right_col:
    with st.container(border=True):
        st.markdown('<div class="section-heading">2. Ask a question</div>', unsafe_allow_html=True)

        question = st.text_input(
            "Enter your question about the uploaded PDFs",
            key="question_input",
            placeholder="Example: What does the document say about data communication?"
        )

        if st.button("Ask", use_container_width=True):
            if not st.session_state.vector_store_id:
                st.warning("Please index PDFs first.")
            elif not question.strip():
                st.warning("Please enter a question.")
            else:
                try:
                    with st.spinner("Searching documents and generating answer..."):
                        response = ask_question(question, st.session_state.vector_store_id)
                        answer = get_response_text(response)
                        evidence = search_evidence(question, st.session_state.vector_store_id)

                    st.session_state.last_answer = answer
                    st.session_state.last_evidence = evidence

                except Exception as e:
                    st.error(f"An error occurred while asking the question: {e}")

        if st.session_state.last_answer:
            st.write("")
            st.subheader("Answer")

            if st.session_state.last_uploaded_filenames:
                st.write(f"**Source file(s):** {', '.join(st.session_state.last_uploaded_filenames)}")

            st.caption("Answer based on retrieved document evidence.")

            st.markdown(
                f'<div class="answer-box">{st.session_state.last_answer}</div>',
                unsafe_allow_html=True
            )

            with st.expander("Show retrieved evidence", expanded=False):
                evidence = st.session_state.last_evidence
                evidence_data = evidence.model_dump() if hasattr(evidence, "model_dump") else evidence
                results = evidence_data.get("data", [])

                if not results:
                    st.write("No evidence found.")
                else:
                    for i, item in enumerate(results[:2], start=1):
                        filename = item.get("filename", "Unknown file")
                        score = item.get("score", 0)
                        content_list = item.get("content", [])

                        st.markdown('<div class="evidence-box">', unsafe_allow_html=True)
                        st.markdown(f"**Evidence {i}**")
                        st.markdown(
                            f'<div class="muted-text">File: {filename} • Score: {score:.3f}</div>',
                            unsafe_allow_html=True
                        )

                        for content_item in content_list:
                            if content_item.get("type") == "text":
                                text = content_item.get("text", "")
                                text = text.replace("◼", "•")
                                if len(text) > 500:
                                    text = text[:500] + "..."
                                st.write(text)

                        st.markdown('</div>', unsafe_allow_html=True)