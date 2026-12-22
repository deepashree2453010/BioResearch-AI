import streamlit as st
from config.settings import APP_NAME, MAX_UPLOAD_MB, TOP_K
from core.pdf_processor import extract_pdf_text
from core.text_chunker import chunk_pages
from core.vector_store import VectorStore
from core.rag_pipeline import answer_question
from core.paper_comparator import compare_papers
from security.file_validator import FileValidationError
from security.security_utils import new_session_id, sha256_bytes
from database.db import init_db, save_history
from services.feedback_service import submit_feedback
from services.history_service import list_history, clear_history

st.set_page_config(page_title=APP_NAME, page_icon="🔬", layout="wide")
init_db()
if "session_id" not in st.session_state:
    st.session_state.session_id = new_session_id()
if "store" not in st.session_state:
    st.session_state.store = VectorStore()
if "documents" not in st.session_state:
    st.session_state.documents = {}
if "last_question" not in st.session_state:
    st.session_state.last_question = ""
if "last_answer" not in st.session_state:
    st.session_state.last_answer = ""
if "last_sources" not in st.session_state:
    st.session_state.last_sources = []

st.title("🔬 BioResearch AI")
st.caption("A scientific literature assistant that answers from your uploaded papers and shows supporting pages.")
st.info("Research support only — not a medical diagnosis tool. Verify important findings against the original paper.")

with st.sidebar:
    st.header("Research workspace")
    uploads = st.file_uploader("Upload scientific papers (PDF)", type=["pdf"], accept_multiple_files=True,
                               help=f"Maximum {MAX_UPLOAD_MB} MB per PDF.")
    if st.button("Process selected papers", type="primary", use_container_width=True):
        if not uploads:
            st.warning("Select at least one PDF first.")
        else:
            progress = st.progress(0)
            successful = 0
            for idx, uploaded in enumerate(uploads):
                raw = uploaded.getvalue()
                digest = sha256_bytes(raw)
                if digest in st.session_state.documents:
                    st.caption(f"Already processed: {uploaded.name}")
                    progress.progress((idx + 1) / len(uploads))
                    continue
                try:
                    pages = extract_pdf_text(uploaded.name, raw)
                    chunks = chunk_pages(pages)
                    st.session_state.store.add_chunks(chunks)
                    st.session_state.documents[digest] = {"name": uploaded.name, "pages": len(pages), "chunks": len(chunks)}
                    successful += 1
                    st.success(f"Processed {uploaded.name}: {len(pages)} text pages, {len(chunks)} chunks")
                except (FileValidationError, ValueError) as exc:
                    st.error(f"{uploaded.name}: {exc}")
                except Exception as exc:
                    st.error(f"Could not process {uploaded.name}. Check the file and try again.")
                progress.progress((idx + 1) / len(uploads))
            if successful:
                st.success(f"Added {successful} paper(s) to this session.")
    st.divider()
    st.subheader("Loaded papers")
    if st.session_state.documents:
        for item in st.session_state.documents.values():
            st.write(f"📄 **{item['name']}**")
            st.caption(f"{item['pages']} pages · {item['chunks']} chunks")
        if st.button("Clear uploaded papers", use_container_width=True):
            st.session_state.store = VectorStore()
            st.session_state.documents = {}
            st.session_state.last_sources = []
            st.rerun()
    else:
        st.caption("No papers processed yet.")

ask_tab, compare_tab, history_tab = st.tabs(["💬 Ask research questions", "⚖️ Compare papers", "🕘 History"])
with ask_tab:
    st.subheader("Ask your papers")
    question = st.text_area("Research question", placeholder="What methodology did the authors use, and what were the main findings?", max_chars=2000)
    if st.button("Generate evidence-based answer", type="primary", disabled=not st.session_state.documents):
        try:
            with st.spinner("Searching papers and generating an answer..."):
                answer, sources = answer_question(st.session_state.store, question, top_k=TOP_K)
            st.session_state.last_question, st.session_state.last_answer, st.session_state.last_sources = question, answer, sources
            save_history(st.session_state.session_id, question, answer)
        except Exception as exc:
            st.error(f"Unable to generate an answer: {exc}")
    if st.session_state.last_answer:
        st.markdown("### Answer")
        st.markdown(st.session_state.last_answer)
        st.markdown("### Retrieved evidence")
        for source in st.session_state.last_sources:
            with st.expander(f"{source['document_name']} · Page {source['page_number']} · Similarity {source['score']:.3f}"):
                st.caption(source["chunk_id"])
                st.write(source["text"])
        st.divider()
        st.markdown("**Was this answer useful?**")
        col1, col2 = st.columns(2)
        if col1.button("👍 Helpful"):
            submit_feedback(st.session_state.session_id, st.session_state.last_question, "helpful")
            st.success("Thank you for your feedback.")
        if col2.button("👎 Not helpful"):
            st.session_state.show_feedback_comment = True
        if st.session_state.get("show_feedback_comment"):
            comment = st.text_area("What was wrong or missing?", max_chars=1000)
            if st.button("Submit feedback"):
                submit_feedback(st.session_state.session_id, st.session_state.last_question, "not_helpful", comment)
                st.session_state.show_feedback_comment = False
                st.success("Feedback submitted.")
    elif not st.session_state.documents:
        st.info("Upload and process at least one research paper to begin.")

with compare_tab:
    st.subheader("Compare two research papers")
    names = sorted({v["name"] for v in st.session_state.documents.values()})
    if len(names) >= 2:
        left, right = st.columns(2)
        paper_a = left.selectbox("First paper", names, key="paper_a")
        options_b = [n for n in names if n != paper_a]
        paper_b = right.selectbox("Second paper", options_b, key="paper_b")
        if st.button("Compare papers", type="primary"):
            try:
                with st.spinner("Comparing retrieved evidence..."):
                    answer, sources = compare_papers(st.session_state.store, paper_a, paper_b)
                st.markdown(answer)
                with st.expander("View supporting passages"):
                    for source in sources:
                        st.markdown(f"**{source['document_name']} — page {source['page_number']}**")
                        st.write(source["text"])
            except Exception as exc:
                st.error(f"Comparison failed: {exc}")
    else:
        st.info("Process at least two differently named PDFs to compare papers.")

with history_tab:
    st.subheader("Your question history")
    history = list_history(st.session_state.session_id)
    if history:
        if st.button("Clear my history"):
            clear_history(st.session_state.session_id)
            st.rerun()
        for q, a, created in history:
            with st.expander(f"{created} · {q[:100]}"):
                st.write(a)
    else:
        st.caption("No questions in this browser session yet.")

st.divider()
st.caption("BioResearch AI · Answers may be incomplete. Always verify claims and citations in the original publication.")
