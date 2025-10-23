import validators
import streamlit as st
import requests
from bs4 import BeautifulSoup

from langchain.prompts import PromptTemplate
from langchain_groq import ChatGroq
from langchain.chains.summarize import load_summarize_chain
from langchain.document_loaders import YoutubeLoader, UnstructuredURLLoader
from langchain.schema import Document

st.set_page_config(page_title="🦜 Summarizer", page_icon="🦜")
st.title("🦜 Summarize Text From YT or Website")

# ---------------------------
# Sidebar: API key (persist)
# ---------------------------
if "groq_api_key" not in st.session_state:
    st.session_state.groq_api_key = ""

with st.sidebar:
    groq_api_key = st.text_input(
        "Groq API Key",
        value=st.session_state.groq_api_key,
        type="password",
        help="Your key is only used locally in this session."
    )
    st.session_state.groq_api_key = groq_api_key

# ---------------------------
# URL input
# ---------------------------
generic_url = st.text_input("URL", placeholder="https://...")

# ---------------------------
# Helpers
# ---------------------------
UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_5_1) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/116.0.0.0 Safari/537.36"
)

def simple_bs_extract(url: str) -> list[Document]:
    """Fallback extractor: requests + BeautifulSoup (no JS)."""
    try:
        resp = requests.get(url, headers={"User-Agent": UA}, timeout=20)
        resp.raise_for_status()
        html = resp.text

        soup = BeautifulSoup(html, "lxml")
        # Remove noisy tags
        for t in soup(["script", "style", "noscript", "header", "footer", "nav", "svg", "img"]):
            t.decompose()

        parts = []
        # Prefer structured text
        selectors = ["h1", "h2", "h3", "p", "li", "article", "section"]
        for sel in selectors:
            for el in soup.select(sel):
                txt = el.get_text(separator=" ", strip=True)
                if txt and len(txt) > 40:
                    parts.append(txt)

        # Fallback: all text
        if not parts:
            text = soup.get_text(separator=" ", strip=True)
            if text:
                parts = [text]

        # Meta/title boost
        title = (soup.title.string.strip() if soup.title and soup.title.string else "")
        descr_tag = soup.find("meta", attrs={"name": "description"}) or soup.find("meta", attrs={"property": "og:description"})
        descr = descr_tag.get("content", "").strip() if descr_tag else ""

        preface = "\n".join(x for x in [title, descr] if x)
        body = "\n".join(parts)
        content = "\n\n".join(x for x in [preface, body] if x)

        if content.strip():
            return [Document(page_content=content, metadata={"source": url, "extracted_by": "requests+bs4"})]
        return []
    except Exception:
        return []

def load_docs(url: str) -> tuple[list[Document], str]:
    """Try YT -> Unstructured (with headers) -> requests+bs4."""
    # YouTube path
    if "youtube.com" in url or "youtu.be" in url:
        try:
            docs = YoutubeLoader.from_youtube_url(url, add_video_info=True).load()
            if docs and any((d.page_content or "").strip() for d in docs):
                return docs, "youtube_transcript"
        except Exception:
            pass
        # Fallback to page parse
        bs_docs = simple_bs_extract(url)
        if bs_docs:
            return bs_docs, "youtube_html_fallback"
        return [], "youtube_empty"

    # Unstructured with headers
    try:
        uloader = UnstructuredURLLoader(
            urls=[url],
            ssl_verify=False,
            headers={"User-Agent": UA},
        )
        docs = uloader.load()
        if docs and any((getattr(d, "page_content", "") or "").strip() for d in docs):
            return docs, "unstructured"
    except Exception:
        pass

    # Requests + bs4 fallback
    bs_docs = simple_bs_extract(url)
    if bs_docs:
        return bs_docs, "requests_bs4"

    return [], "empty"

def trim_docs(docs, max_chars: int = 60_000):
    """Cap total characters to avoid API 400s for too-long inputs."""
    total, out = 0, []
    for d in docs:
        text = (getattr(d, "page_content", "") or "").strip()
        if not text:
            continue
        space = max_chars - total
        if space <= 0:
            break
        try:
            out.append(type(d)(page_content=text[:space], metadata=getattr(d, "metadata", {})))
        except Exception:
            out.append(Document(page_content=text[:space], metadata=getattr(d, "metadata", {})))
        total += min(len(text), space)
    return out

# Prompts
MAP_PROMPT = PromptTemplate.from_template(
    "Summarize the following chunk faithfully and concisely. "
    "Preserve key facts (names, numbers), avoid speculation.\n\n{text}\n\nChunk summary:"
)
COMBINE_PROMPT = PromptTemplate.from_template(
    "Combine the following chunk summaries into a single ~300-word summary that is clear, "
    "non-redundant, and faithful to the source. Do not invent details.\n\n{text}\n\nFinal summary:"
)
STUFF_PROMPT = PromptTemplate.from_template(
    "Write a ~300-word faithful summary of the text below. Be concise and avoid speculation.\n\n{text}\n\nSummary:"
)

# ---------------------------
# Action
# ---------------------------
if st.button("Summarize"):
    # Basic validations
    if not st.session_state.groq_api_key.strip():
        st.error("Please paste your Groq API Key in the sidebar.")
        st.stop()
    if not validators.url(generic_url):
        st.error("Please enter a valid URL (YouTube or website).")
        st.stop()

    # Load
    with st.spinner("Loading content..."):
        docs, source_used = load_docs(generic_url)

    # Guard: must have text
    if not docs or not any((getattr(d, "page_content", "") or "").strip() for d in docs):
        st.error(
            "No text could be extracted from this URL. "
            "If it's a JS-heavy site, try a different page or share the URL for a quick check."
        )
        st.stop()

    # Preview
    preview = (getattr(docs[0], "page_content", "") or "")[:500]
    st.info(f"Source: {source_used}\n\nPreview (first 500 chars):\n\n{preview}" + ("..." if len(preview) == 500 else ""))

    # Trim large inputs
    trimmed = trim_docs(docs, max_chars=60_000)
    total_chars = sum(len((getattr(d, "page_content", "") or "")) for d in trimmed)

    # Summarize
    with st.spinner("Summarizing..."):
        llm = ChatGroq(
            model="llama-3.1-8b-instant",     # also try: "mixtral-8x7b-32768"
            groq_api_key=st.session_state.groq_api_key,
            temperature=0
        )

        if total_chars < 8_000:
            chain = load_summarize_chain(
                llm,
                chain_type="stuff",
                prompt=STUFF_PROMPT
            )
        else:
            chain = load_summarize_chain(
                llm,
                chain_type="map_reduce",
                map_prompt=MAP_PROMPT,
                combine_prompt=COMBINE_PROMPT
            )

        try:
            summary = chain.run(trimmed)
            st.success(summary)
        except Exception as e:
            import traceback
            st.error("Summarization failed. Likely causes: model name, quota/permissions, or input too large.")
            st.text(str(e))
            st.text(traceback.format_exc())
