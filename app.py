import os
import re
import json
import html
import streamlit as st
import fitz

from google import genai
from google.genai import types
from ddgs import DDGS

from concurrent.futures import ThreadPoolExecutor, as_completed

MODEL = "gemini-3.1-flash-lite"

st.set_page_config(
    page_title="AI Fact Checker",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="collapsed"
)
st.markdown("""
<style>
html, body, [data-testid="stAppViewContainer"] {
    background:
        radial-gradient(circle at 12% 0%, rgba(99,102,241,.15), transparent 28%),
        radial-gradient(circle at 88% 8%, rgba(168,85,247,.12), transparent 26%),
        #070b13 !important;
    color: #f8fafc;
}

[data-testid="stHeader"] {
    background: transparent !important;
}

.block-container {
    max-width: 1280px;
    padding: 28px 30px 70px;
}

.hero {
    position: relative;
    overflow: hidden;
    padding: 40px 42px;
    border-radius: 24px;
    background:
        radial-gradient(circle at 52% -20%, rgba(139,92,246,.40), transparent 30%),
        radial-gradient(circle at 92% 30%, rgba(99,102,241,.30), transparent 28%),
        linear-gradient(135deg, #0d1424 0%, #11153a 48%, #341275 100%);
    border: 1px solid rgba(129,140,248,.42);
    box-shadow: 0 24px 70px rgba(0,0,0,.38), inset 0 1px 0 rgba(255,255,255,.05);
    margin-bottom: 38px;
}

.hero:before {
    content: "";
    position: absolute;
    width: 340px;
    height: 340px;
    left: 40%;
    top: -270px;
    background: radial-gradient(circle, rgba(139,92,246,.48), transparent 68%);
    pointer-events: none;
}

.hero:after {
    content: "✦    ·        ✦";
    position: absolute;
    right: 30px;
    top: 22px;
    color: rgba(196,181,253,.35);
    font-size: 24px;
    letter-spacing: 24px;
    pointer-events: none;
}

.hero-inner {
    position: relative;
    z-index: 2;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 34px;
}

.hero-copy {
    min-width: 0;
    flex: 1;
}

.hero-badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 7px 12px;
    border-radius: 999px;
    background: rgba(99,102,241,.11);
    border: 1px solid rgba(129,140,248,.18);
    color: #dbeafe;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: .8px;
    margin-bottom: 15px;
}

.hero-title {
    color: #ffffff;
    font-size: clamp(44px, 4.6vw, 62px);
    font-weight: 900;
    letter-spacing: -2.4px;
    line-height: 1.05;
    margin: 0;
}

.hero-title .accent {
    background: linear-gradient(90deg, #a78bfa, #c084fc, #60a5fa);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
}

.hero-subtitle {
    color: #cbd5e1;
    font-size: 16px;
    line-height: 1.65;
    max-width: 760px;
    margin-top: 14px;
}

.hero-subtitle b {
    color: #f8fafc;
}

.hero-chips {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    margin-top: 24px;
}

.hero-chip {
    display: flex;
    align-items: center;
    gap: 9px;
    min-width: 150px;
    padding: 11px 13px;
    border-radius: 13px;
    background: rgba(15,23,42,.48);
    border: 1px solid rgba(148,163,184,.16);
    box-shadow: inset 0 1px 0 rgba(255,255,255,.04);
}

.hero-chip-icon {
    width: 28px;
    height: 28px;
    border-radius: 9px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: rgba(99,102,241,.18);
    font-size: 14px;
}

.hero-chip-title {
    color: #f8fafc;
    font-size: 12px;
    font-weight: 800;
}

.hero-chip-text {
    color: #94a3b8;
    font-size: 10px;
    margin-top: 2px;
}

.hero-panel {
    flex: 0 0 430px;
    padding: 22px;
    border-radius: 19px;
    background: linear-gradient(145deg, rgba(30,27,75,.76), rgba(15,23,42,.64));
    border: 1px solid rgba(196,181,253,.20);
    backdrop-filter: blur(14px);
    box-shadow: inset 0 1px 0 rgba(255,255,255,.06), 0 18px 45px rgba(0,0,0,.20);
}

.hero-panel-label {
    color: #c4b5fd;
    font-size: 11px;
    font-weight: 850;
    text-transform: uppercase;
    letter-spacing: 1.1px;
    margin-bottom: 7px;
}

.hero-panel-title {
    color: #ffffff;
    font-size: 17px;
    font-weight: 850;
    margin-bottom: 17px;
}

.pipeline {
    display: flex;
    align-items: center;
    gap: 8px;
}

.pipeline-step {
    flex: 1;
    text-align: center;
}

.pipeline-icon {
    width: 43px;
    height: 43px;
    margin: 0 auto 8px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    background: rgba(15,23,42,.76);
    border: 1px solid rgba(129,140,248,.75);
    box-shadow: 0 0 20px rgba(99,102,241,.14);
    font-size: 18px;
}

.pipeline-step:nth-child(2) .pipeline-icon {
    border-color: rgba(96,165,250,.75);
}

.pipeline-step:nth-child(3) .pipeline-icon {
    border-color: rgba(236,72,153,.75);
}

.pipeline-name {
    color: #e2e8f0;
    font-size: 11px;
    font-weight: 800;
}

.pipeline-sub {
    color: #64748b;
    font-size: 9px;
    margin-top: 3px;
}

.pipeline-line {
    height: 1px;
    flex: .55;
    background: repeating-linear-gradient(90deg, #64748b 0 4px, transparent 4px 8px);
    margin-top: -31px;
}

.hero-stats {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 1px;
    margin-top: 19px;
    padding-top: 15px;
    border-top: 1px solid rgba(148,163,184,.15);
}

.hero-stat {
    text-align: center;
}

.hero-stat-value {
    color: #c4b5fd;
    font-size: 13px;
    font-weight: 850;
}

.hero-stat-label {
    color: #64748b;
    font-size: 9px;
    margin-top: 3px;
}

.section-title {
    color: #f8fafc;
    font-size: 28px;
    font-weight: 900;
    letter-spacing: -.5px;
    margin-top: 30px;
    margin-bottom: 18px;
}

.info-card {
    position: relative;
    overflow: hidden;
    min-height: 132px;
    padding: 24px 22px;
    display: grid;
    grid-template-columns: 42px 58px 1fr;
    grid-template-rows: auto 1fr;
    column-gap: 14px;
    align-items: center;
    background:
        radial-gradient(circle at 100% 0%, rgba(99,102,241,.10), transparent 38%),
        linear-gradient(145deg, #0e1628 0%, #0b1220 100%);
    border: 1px solid #263452;
    border-radius: 19px;
    box-shadow: 0 14px 34px rgba(0,0,0,.24), inset 0 1px 0 rgba(255,255,255,.025);
    transition: transform .2s ease, border-color .2s ease, box-shadow .2s ease;
}

.info-card:before {
    content: "";
    position: absolute;
    left: 0;
    top: 0;
    bottom: 0;
    width: 3px;
    background: linear-gradient(180deg, #8b5cf6, #3b82f6);
}

.info-card:hover {
    transform: translateY(-4px);
    border-color: #5b67b8;
    box-shadow: 0 20px 42px rgba(79,70,229,.18);
}

.info-icon {
    grid-column: 2;
    grid-row: 1 / span 2;
    width: 48px;
    height: 48px;
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(145deg, rgba(99,102,241,.14), rgba(30,41,59,.65));
    border: 1px solid rgba(129,140,248,.18);
    font-size: 23px;
    margin: 0;
}

.info-title {
    grid-column: 3;
    grid-row: 1;
    color: #ffffff;
    font-size: 17px;
    font-weight: 850;
    line-height: 1.2;
    align-self: end;
}

.info-number {
    grid-column: 1;
    grid-row: 1 / span 2;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 34px;
    height: 34px;
    margin: 0;
    border-radius: 50%;
    background: linear-gradient(135deg, #6366f1, #8b5cf6);
    color: #ffffff;
    font-size: 11px;
    font-weight: 900;
    box-shadow: 0 7px 18px rgba(99,102,241,.25);
}

.info-text {
    grid-column: 3;
    grid-row: 2;
    color: #94a3b8;
    font-size: 12px;
    line-height: 1.65;
    margin-top: 7px;
    align-self: start;
}

.c1 .info-card {}
.upload-intro {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 18px;
    padding: 14px 17px;
    margin: 0 0 10px;
    border-radius: 15px;
    background: rgba(15,23,42,.42);
    border: 1px solid rgba(99,102,241,.15);
}

.upload-intro-title {
    color: #f8fafc;
    font-size: 14px;
    font-weight: 850;
}

.upload-intro-text {
    color: #94a3b8;
    font-size: 11px;
    margin-top: 3px;
}

.upload-pill {
    white-space: nowrap;
    padding: 7px 10px;
    border-radius: 999px;
    background: rgba(99,102,241,.10);
    border: 1px solid rgba(129,140,248,.18);
    color: #c4b5fd;
    font-size: 10px;
    font-weight: 800;
}

[data-testid="stFileUploader"] {
    background: radial-gradient(circle at 15% 50%, rgba(99,102,241,.08), transparent 28%), #0b1220 !important;
    border: 2px dashed #7c3aed !important;
    border-radius: 21px !important;
    padding: 25px !important;
    min-height: 112px !important;
    box-shadow: 0 18px 42px rgba(0,0,0,.24), inset 0 1px 0 rgba(255,255,255,.03);
    transition: border-color .2s ease, box-shadow .2s ease, transform .2s ease;
}

[data-testid="stFileUploader"]:hover {
    border-color: #c084fc !important;
    box-shadow: 0 18px 45px rgba(124,58,237,.17) !important;
}

[data-testid="stFileUploader"] button {
    border-radius: 11px !important;
    border: 1px solid #475569 !important;
    background: #111827 !important;
    color: #f8fafc !important;
    font-weight: 800 !important;
}

.stButton > button {
    width: 100%;
    min-height: 52px;
    border: none !important;
    border-radius: 14px !important;
    background: linear-gradient(135deg, #4f46e5, #8b5cf6) !important;
    color: #ffffff !important;
    font-size: 15px !important;
    font-weight: 800 !important;
    box-shadow: 0 10px 28px rgba(99,102,241,.25);
    transition: transform .2s ease, box-shadow .2s ease;
}

.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 15px 35px rgba(99,102,241,.38);
}

[data-testid="stExpander"] {
    background: #0d1422 !important;
    border: 1px solid #263044 !important;
    border-radius: 17px !important;
}

[data-testid="stExpander"] summary {
    color: #f8fafc !important;
}

textarea {
    background: #0b1220 !important;
    color: #e2e8f0 !important;
    border: 1px solid #334155 !important;
    border-radius: 12px !important;
}

[data-testid="stAlert"] {
    border-radius: 14px !important;
}

[data-testid="stMetric"] {
    background: linear-gradient(145deg,#101827,#0d1422) !important;
    border: 1px solid #263044 !important;
    border-radius: 17px !important;
    padding: 18px !important;
}

[data-testid="stMetricLabel"] {
    color: #94a3b8 !important;
}

[data-testid="stMetricValue"] {
    color: #ffffff !important;
}

.summary-grid > div {
    transition: transform .18s ease, box-shadow .18s ease;
}

.summary-grid > div:hover {
    transform: translateY(-3px);
    box-shadow: 0 12px 28px rgba(0,0,0,.22);
}

.source-card {
    transition: transform .18s ease, border-color .18s ease, background .18s ease, box-shadow .18s ease;
}

.source-card:hover {
    transform: translateY(-2px);
    border-color: #818cf8 !important;
    background: linear-gradient(135deg,#151d31,#111827) !important;
    box-shadow: 0 8px 22px rgba(99,102,241,.16);
}

.results-divider {
    height: 1px;
    margin: 28px 0;
    background: linear-gradient(90deg, transparent, #334155, transparent);
}

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

@media (max-width: 900px) {
    .hero-inner {
        display: block;
    }

    .hero-panel {
        margin-top: 24px;
        width: 100%;
        box-sizing: border-box;
    }
}

@media (max-width: 700px) {
    .block-container {
        padding: 20px 16px 50px;
    }

    .hero {
        padding: 28px 22px;
    }

    .hero-title {
        font-size: 38px;
    }

    .hero-chips {
        display: grid;
        grid-template-columns: 1fr;
    }

    .upload-intro {
        display: block;
    }

    .upload-pill {
        display: inline-block;
        margin-top: 10px;
    }
}
</style>
""", unsafe_allow_html=True)

st.html("""
<div class="hero">
    <div class="hero-inner">

        <div class="hero-copy">
            <div class="hero-badge">✦ AI-POWERED &nbsp;•&nbsp; LIVE WEB EVIDENCE</div>

            <div class="hero-title">
                AI Fact <span class="accent">Checker</span>
            </div>

            <div class="hero-subtitle">
                Upload a PDF and instantly verify factual claims using live web evidence.
                Discover which claims are <b>verified</b>, <b>outdated</b>, or <b>false</b>.
            </div>

            <div class="hero-chips">
                <div class="hero-chip">
                    <div class="hero-chip-icon">🌐</div>
                    <div>
                        <div class="hero-chip-title">Live Web Search</div>
                        <div class="hero-chip-text">Real-time sources</div>
                    </div>
                </div>
                <div class="hero-chip">
                    <div class="hero-chip-icon">✦</div>
                    <div>
                        <div class="hero-chip-title">AI Verification</div>
                        <div class="hero-chip-text">Gemini-powered</div>
                    </div>
                </div>
                <div class="hero-chip">
                    <div class="hero-chip-icon">◆</div>
                    <div>
                        <div class="hero-chip-title">Clear Verdicts</div>
                        <div class="hero-chip-text">Easy to understand</div>
                    </div>
                </div>
            </div>
        </div>

        <div class="hero-panel">
            <div class="hero-panel-label">Verification Pipeline</div>
            <div class="hero-panel-title">Evidence → AI Verdict</div>

            <div class="pipeline">
                <div class="pipeline-step">
                    <div class="pipeline-icon">📄</div>
                    <div class="pipeline-name">Upload PDF</div>
                    <div class="pipeline-sub">Extract claims</div>
                </div>
                <div class="pipeline-line"></div>
                <div class="pipeline-step">
                    <div class="pipeline-icon">🌐</div>
                    <div class="pipeline-name">Search Web</div>
                    <div class="pipeline-sub">Find evidence</div>
                </div>
                <div class="pipeline-line"></div>
                <div class="pipeline-step">
                    <div class="pipeline-icon">🧠</div>
                    <div class="pipeline-name">AI Verdict</div>
                    <div class="pipeline-sub">Get result</div>
                </div>
            </div>

            <div class="hero-stats">
                <div class="hero-stat">
                    <div class="hero-stat-value">Live</div>
                    <div class="hero-stat-label">Web Evidence</div>
                </div>
                <div class="hero-stat">
                    <div class="hero-stat-value">AI</div>
                    <div class="hero-stat-label">Verification</div>
                </div>
                <div class="hero-stat">
                    <div class="hero-stat-value">3</div>
                    <div class="hero-stat-label">Verdict Types</div>
                </div>
            </div>
        </div>

    </div>
</div>
""")

st.markdown(
    '<div class="section-title">✦ How it works</div>',
    unsafe_allow_html=True
)

c1, c2, c3 = st.columns(3)

with c1:

    st.html("""
    <div class="info-card">
        <div class="info-number">01</div>
        <div class="info-icon">📄</div>
        <div class="info-title">Upload PDF</div>
        <div class="info-text">
            Upload a document containing factual claims,
            statistics, dates, numbers or statements.
        </div>
    </div>
    """)

with c2:

    st.html("""
    <div class="info-card">
        <div class="info-number">02</div>
        <div class="info-icon">🌐</div>
        <div class="info-title">Search Live Web</div>
        <div class="info-text">
            Relevant live web sources are searched
            to find supporting or contradicting evidence.
        </div>
    </div>
    """)

with c3:

    st.html("""
    <div class="info-card">
        <div class="info-number">03</div>
        <div class="info-icon">🧠</div>
        <div class="info-title">Get AI Verdict</div>
        <div class="info-text">
            Gemini compares the evidence and gives
            a clear fact-checking verdict for each claim.
        </div>
    </div>
    """)

st.markdown(
    '<div class="section-title">📤 Upload your document</div>',
    unsafe_allow_html=True
)

st.html("""
<div class="upload-intro">
    <div>
        <div class="upload-intro-title">📄 Drop your PDF here</div>
        <div class="upload-intro-text">or click to browse files · factual claims will be extracted automatically</div>
    </div>
    <div class="upload-pill">PDF ONLY &nbsp;•&nbsp; UP TO 200 MB</div>
</div>
""")

uploaded_file = st.file_uploader(
    "Choose a PDF file",
    type=["pdf"],
    label_visibility="collapsed"
)

def get_api_key():

    try:

        if "GEMINI_API_KEY" in st.secrets:

            return st.secrets["GEMINI_API_KEY"]

    except Exception:

        pass

    return os.getenv("GEMINI_API_KEY")

def create_client(api_key):

    return genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(
            timeout=60000
        )
    )

def extract_pdf_text(file_bytes):

    document = fitz.open(
        stream=file_bytes,
        filetype="pdf"
    )

    pages = []

    for page in document:

        text = page.get_text()

        if text:

            pages.append(text)

    document.close()

    return "\n".join(pages)

def extract_claims(pdf_text):

    claims = []

    text = pdf_text.replace(
        "\r\n",
        "\n"
    )

    text = text.replace(
        "\r",
        "\n"
    )

    numbered_pattern = re.compile(
        r"(?:^|\n)\s*"
        r"(?:claim\s*)?"
        r"\d+"
        r"\s*[\.\):\-]"
        r"\s*"
        r"(.+?)"
        r"(?=\n\s*(?:claim\s*)?\d+\s*[\.\):\-]|\Z)",
        re.IGNORECASE | re.DOTALL
    )

    matches = numbered_pattern.findall(text)

    for match in matches:

        claim = re.sub(
            r"\s+",
            " ",
            match
        ).strip()

        if len(claim) >= 15:

            claims.append(claim)

    if not claims:

        normalized = re.sub(
            r"\s+",
            " ",
            text
        ).strip()

        sentences = re.split(
            r"(?<=[.!?])\s+",
            normalized
        )

        factual_words = [
            "was",
            "is",
            "are",
            "were",
            "has",
            "have",
            "released",
            "launched",
            "founded",
            "invented",
            "developed",
            "introduced",
            "created",
            "discovered",
            "first",
            "approximately",
            "million",
            "billion",
            "percent",
            "%",
            "years",
            "temperature",
            "degrees",
            "revenue",
            "users",
            "sales",
            "market",
            "increased",
            "decreased"
        ]

        for sentence in sentences:

            sentence = sentence.strip()

            if len(sentence) < 20:

                continue

            lower = sentence.lower()

            if any(
                word in lower
                for word in factual_words
            ):

                claims.append(sentence)

    final_claims = []

    seen = set()

    for claim in claims:

        claim = re.sub(
            r"^\s*(?:claim\s*)?\d+\s*[\.\):\-]\s*",
            "",
            claim,
            flags=re.IGNORECASE
        ).strip()

        if len(claim) < 15:

            continue

        key = claim.lower()

        if key not in seen:

            seen.add(key)

            final_claims.append(claim)

    return final_claims

def build_search_query(claim):

    lower = claim.lower()

    if any(
        word in lower
        for word in [
            "earth",
            "moon",
            "planet",
            "sun",
            "boil",
            "temperature",
            "celsius",
            "fahrenheit",
            "gravity",
            "scientific",
            "years old",
            "bones"
        ]
    ):

        return (
            f'"{claim}" '
            f'scientific reliable source'
        )

    if any(
        word in lower
        for word in [
            "python",
            "iphone",
            "software",
            "technology",
            "technical",
            "processor",
            "ram",
            "storage",
            "version"
        ]
    ):

        return (
            f'"{claim}" '
            f'official source'
        )

    if any(
        word in lower
        for word in [
            "released",
            "launched",
            "founded",
            "invented",
            "first",
            "history",
            "introduced",
            "created",
            "discovered"
        ]
    ):

        return (
            f'"{claim}" '
            f'history reliable source'
        )

    if any(
        word in lower
        for word in [
            "%",
            "percent",
            "revenue",
            "profit",
            "sales",
            "market",
            "users",
            "growth",
            "million",
            "billion",
            "statistics"
        ]
    ):

        return (
            f'"{claim}" '
            f'latest statistics reliable source'
        )

    return (
        f'"{claim}" '
        f'reliable evidence'
    )

def search_claim(claim):

    query = build_search_query(claim)

    sources = []

    try:

        with DDGS() as ddgs:

            results = ddgs.text(
                query,
                region="us-en",
                safesearch="moderate",
                max_results=5
            )

            for result in results:

                url = result.get(
                    "href",
                    ""
                )

                if not url:

                    continue

                sources.append({

                    "title": result.get(
                        "title",
                        "Source"
                    ),

                    "snippet": result.get(
                        "body",
                        ""
                    )[:1000],

                    "url": url
                })

    except Exception as e:

        return {
            "claim": claim,
            "query": query,
            "sources": [],
            "error": str(e)
        }

    return {
        "claim": claim,
        "query": query,
        "sources": sources
    }

def search_all_claims(claims):

    evidence = [
        None
        for _ in claims
    ]

    workers = min(
        8,
        max(
            1,
            len(claims)
        )
    )

    with ThreadPoolExecutor(
        max_workers=workers
    ) as executor:

        jobs = {

            executor.submit(
                search_claim,
                claim
            ): index

            for index, claim
            in enumerate(claims)
        }

        for future in as_completed(jobs):

            index = jobs[future]

            try:

                evidence[index] = (
                    future.result()
                )

            except Exception as e:

                evidence[index] = {

                    "claim": claims[index],

                    "query": "",

                    "sources": [],

                    "error": str(e)
                }

    return evidence

def verify_claims(
    client,
    claims,
    evidence
):

    evidence_text = ""

    for index, claim in enumerate(
        claims
    ):

        evidence_text += (
            "\n\n"
            "================================================\n"
        )

        evidence_text += (
            f"CLAIM {index + 1}\n"
        )

        evidence_text += (
            claim + "\n\n"
        )

        evidence_text += (
            "LIVE WEB EVIDENCE:\n"
        )

        sources = evidence[index][
            "sources"
        ]

        if sources:

            for source in sources:

                evidence_text += (
                    f"TITLE: "
                    f"{source['title']}\n"
                )

                evidence_text += (
                    f"SNIPPET: "
                    f"{source['snippet']}\n"
                )

                evidence_text += (
                    f"URL: "
                    f"{source['url']}\n\n"
                )

        else:

            evidence_text += (
                "No search results found.\n"
            )

    prompt = f"""
You are an expert automated fact-checking system.

Fact-check EVERY claim using the supplied live web evidence.

Return EXACTLY ONE result for every claim.

There are ONLY THREE statuses:

VERIFIED
INACCURATE / OUTDATED
FALSE

NEVER return UNVERIFIED.

STATUS DEFINITIONS:

VERIFIED:
Reliable evidence supports the claim.

INACCURATE / OUTDATED:
The claim was once or partly correct but contains
an outdated date, number, statistic, measurement,
or information that has changed.

FALSE:
Reliable evidence directly contradicts the claim.

RULES:

1. Do not invent facts.

2. Do not mark a claim FALSE simply because one
source does not mention it.

3. Consider all supplied sources.

4. Prefer authoritative sources.

5. Scientific claims should use scientific,
government, university or reputable scientific sources.

6. Technology claims should prefer official sources.

7. Historical claims should use reputable sources.

8. For statistics compare the exact number and date.

9. Clearly supported claims are VERIFIED.

10. Clearly contradicted claims are FALSE.

11. Clearly outdated claims are INACCURATE / OUTDATED.

12. Every claim MUST receive one of the three statuses.

Return ONLY valid JSON.

For every claim return:

claim
status
explanation
correct_fact

The status MUST be exactly:

VERIFIED
INACCURATE / OUTDATED
FALSE

CLAIMS AND EVIDENCE:

{evidence_text}
"""

    schema = {

        "type": "array",

        "items": {

            "type": "object",

            "properties": {

                "claim": {
                    "type": "string"
                },

                "status": {
                    "type": "string",

                    "enum": [
                        "VERIFIED",
                        "INACCURATE / OUTDATED",
                        "FALSE"
                    ]
                },

                "explanation": {
                    "type": "string"
                },

                "correct_fact": {
                    "type": "string"
                }
            },

            "required": [
                "claim",
                "status",
                "explanation",
                "correct_fact"
            ]
        }
    }

    try:

        response = client.models.generate_content(

            model=MODEL,

            contents=prompt,

            config=types.GenerateContentConfig(

                response_mime_type="application/json",

                response_schema=schema,

                temperature=0
            )
        )

        return json.loads(
            response.text
        )

    except Exception as e:

        return {
            "error": str(e)
        }

def normalize_status(status):

    if not status:

        return (
            "🟢",
            "VERIFIED",
            "#22c55e",
            "#052e16"
        )

    status = status.upper().strip()

    if "INACCURATE" in status:

        return (
            "🟡",
            "INACCURATE / OUTDATED",
            "#f59e0b",
            "#451a03"
        )

    if status == "FALSE":

        return (
            "🔴",
            "FALSE",
            "#ef4444",
            "#450a0a"
        )

    return (
        "🟢",
        "VERIFIED",
        "#22c55e",
        "#052e16"
    )

def render_result_card(
    result,
    sources
):

    claim = html.escape(
        str(
            result.get(
                "claim",
                ""
            )
        )
    )

    explanation = html.escape(
        str(
            result.get(
                "explanation",
                ""
            )
        )
    )

    correct_fact = html.escape(
        str(
            result.get(
                "correct_fact",
                ""
            )
        )
    )

    icon, label, accent, dark_bg = normalize_status(
        result.get(
            "status",
            "VERIFIED"
        )
    )

    sources_html = ""

    for source in sources:

        title = html.escape(
            str(
                source.get(
                    "title",
                    "Source"
                )
            )
        )

        url = html.escape(
            str(
                source.get(
                    "url",
                    ""
                )
            ),
            quote=True
        )

        if url:

            sources_html += f"""
            <a
                class="source-card"
                href="{url}"
                target="_blank"
                style="
                    display:flex;
                    align-items:center;
                    justify-content:space-between;
                    gap:14px;
                    padding:14px 16px;
                    margin-top:10px;
                    background:linear-gradient(135deg,#111827,#0f172a);
                    border:1px solid #263044;
                    border-radius:12px;
                    color:#e2e8f0;
                    text-decoration:none;
                    font-size:13px;
                    transition:all .2s ease;
                "
            >
                <span style="
                    display:flex;
                    align-items:center;
                    gap:10px;
                    min-width:0;
                ">
                    <span style="
                        width:30px;
                        height:30px;
                        min-width:30px;
                        display:flex;
                        align-items:center;
                        justify-content:center;
                        border-radius:8px;
                        background:rgba(99,102,241,.14);
                        color:#a5b4fc;
                        font-size:14px;
                    ">🔗</span>
                    <span style="
                        overflow:hidden;
                        text-overflow:ellipsis;
                        white-space:nowrap;
                        color:#cbd5e1;
                    ">{title}</span>
                </span>

                <span style="
                    color:#818cf8;
                    font-size:12px;
                    font-weight:700;
                    white-space:nowrap;
                ">Open source ↗</span>
            </a>
            """

    if not sources_html:

        sources_html = """
        <div style="
            color:#64748b;
            font-size:13px;
            margin-top:8px;
        ">
            No web sources were returned.
        </div>
        """

    card_html = f"""

    <div style="
        margin: 0 0 20px 0;
        padding: 0;
        border-radius: 22px;
        overflow: hidden;

        background:
            linear-gradient(
                145deg,
                #111827,
                #0f172a
            );

        border: 1px solid #263044;

        box-shadow:
            0 14px 38px rgba(0,0,0,.25);
    ">

        <!-- STATUS HEADER -->

        <div style="
            padding:20px 24px;

            background:
                linear-gradient(
                    90deg,
                    {dark_bg},
                    rgba(15,23,42,.85)
                );

            border-bottom:
                1px solid #263044;
        ">

            <div style="
                display:flex;
                align-items:center;
                gap:12px;
            ">

                <div style="
                    width:42px;
                    height:42px;

                    border-radius:50%;

                    display:flex;
                    align-items:center;
                    justify-content:center;

                    background:{accent};

                    font-size:21px;

                    box-shadow:
                        0 0 22px {accent};
                ">
                    {icon}
                </div>

                <div>

                    <div style="
                        color:#ffffff;
                        font-size:22px;
                        font-weight:800;
                    ">
                        {label}
                    </div>

                    <div style="
                        color:#94a3b8;
                        font-size:12px;
                        margin-top:2px;
                    ">
                        AI-powered evidence assessment
                    </div>

                </div>

            </div>

        </div>

        <!-- BODY -->

        <div style="
            padding:24px;
        ">

            <div style="
                color:#94a3b8;
                font-size:12px;
                text-transform:uppercase;
                letter-spacing:1px;
                font-weight:700;
                margin-bottom:7px;
            ">
                Claim
            </div>

            <div style="
                color:#f8fafc;
                font-size:17px;
                line-height:1.6;
                font-weight:600;
                margin-bottom:22px;
            ">
                {claim}
            </div>

            <div style="
                color:#94a3b8;
                font-size:12px;
                text-transform:uppercase;
                letter-spacing:1px;
                font-weight:700;
                margin-bottom:7px;
            ">
                Why?
            </div>

            <div style="
                color:#cbd5e1;
                font-size:14px;
                line-height:1.7;
                margin-bottom:22px;
            ">
                {explanation}
            </div>

            <div style="
                color:#94a3b8;
                font-size:12px;
                text-transform:uppercase;
                letter-spacing:1px;
                font-weight:700;
                margin-bottom:7px;
            ">
                Correct Fact
            </div>

            <div style="
                padding:15px 17px;

                border-radius:13px;

                background:
                    linear-gradient(
                        135deg,
                        rgba(34,197,94,.13),
                        rgba(34,197,94,.05)
                    );

                border:
                    1px solid rgba(34,197,94,.20);

                color:#86efac;

                font-size:14px;

                line-height:1.65;

                margin-bottom:22px;
            ">
                {correct_fact}
            </div>

            <div style="
                color:#f8fafc;
                font-size:15px;
                font-weight:700;
                margin-bottom:8px;
            ">
                🔗 Evidence Sources
            </div>

            {sources_html}

        </div>

    </div>
    """

    st.html(card_html)

if uploaded_file is not None:

    pdf_bytes = uploaded_file.read()

    pdf_text = extract_pdf_text(
        pdf_bytes
    )

    if not pdf_text.strip():

        st.error(
            "No readable text was found in this PDF."
        )

        st.stop()

    st.html("""
    <div style="
        padding:14px 18px;
        border-radius:13px;
        background:rgba(34,197,94,.10);
        border:1px solid rgba(34,197,94,.20);
        color:#86efac;
        font-weight:600;
        margin:15px 0 20px 0;
    ">
        ✓ PDF uploaded successfully
    </div>
    """)

    with st.expander(
        "📄 View Extracted PDF Text"
    ):

        st.text_area(
            "PDF content",
            pdf_text,
            height=220,
            label_visibility="collapsed"
        )

    if st.button(
        "🔎 Extract & Verify Claims",
        type="primary"
    ):

        api_key = get_api_key()

        if not api_key:

            st.error(
                "Gemini API key not found."
            )

            st.stop()

        try:

            client = create_client(
                api_key
            )

        except Exception as e:

            st.error(
                f"Gemini initialization failed: {e}"
            )

            st.stop()

        st.markdown(
            '<div class="section-title">'
            '🔍 Identifying Factual Claims'
            '</div>',
            unsafe_allow_html=True
        )

        with st.spinner(
            "Extracting claims from PDF..."
        ):

            claims = extract_claims(
                pdf_text
            )

        if not claims:

            st.error(
                "No factual claims were detected."
            )

            st.stop()

        st.html(f"""
        <div style="
            padding:14px 18px;
            border-radius:13px;

            background:
                rgba(99,102,241,.10);

            border:
                1px solid rgba(99,102,241,.20);

            color:#a5b4fc;

            font-weight:600;
            margin-bottom:15px;
        ">
            ✓ Found {len(claims)} factual claims
        </div>
        """)

        with st.expander(
            "📌 View Identified Claims",
            expanded=True
        ):

            claims_html = ""

            for index, claim in enumerate(
                claims,
                1
            ):

                safe_claim = html.escape(
                    claim
                )

                claims_html += f"""

                <div style="
                    display:flex;
                    gap:13px;
                    align-items:flex-start;

                    padding:15px 17px;

                    margin-bottom:10px;

                    border-radius:14px;

                    background:linear-gradient(145deg,#111827,#0f172a);

                    border:1px solid #263044;
                ">

                    <div style="
                        min-width:28px;
                        height:28px;

                        display:flex;
                        align-items:center;
                        justify-content:center;

                        border-radius:8px;

                        background:
                            rgba(99,102,241,.16);

                        color:#a5b4fc;

                        font-weight:800;

                        font-size:12px;
                    ">
                        {index}
                    </div>

                    <div style="
                        color:#e2e8f0;

                        font-size:14px;

                        line-height:1.6;
                    ">
                        {safe_claim}
                    </div>

                </div>

                """

            st.html(
                claims_html
            )

        st.markdown(
            '<div class="section-title">'
            '🌐 Searching Live Web Evidence'
            '</div>',
            unsafe_allow_html=True
        )

        with st.spinner(
            "Searching live web sources..."
        ):

            evidence = search_all_claims(
                claims
            )

        total_sources = sum(
            len(item["sources"])
            for item in evidence
        )

        st.html(f"""
        <div style="
            padding:16px 20px;

            border-radius:14px;

            background:
                rgba(34,197,94,.10);

            border:
                1px solid rgba(34,197,94,.20);

            color:#86efac;

            font-weight:600;
        ">
            ✓ Found {total_sources} web sources
            for {len(claims)} claims
        </div>
        """)

        st.markdown(
            '<div class="section-title">'
            '🧠 AI Verification'
            '</div>',
            unsafe_allow_html=True
        )

        with st.spinner(
            "Comparing claims with web evidence..."
        ):

            results = verify_claims(
                client,
                claims,
                evidence
            )

        if (
            isinstance(
                results,
                dict
            )
            and
            "error" in results
        ):

            error_text = str(
                results["error"]
            )

            st.error(
                "Gemini verification failed."
            )

            st.code(
                error_text
            )

            if "429" in error_text:

                st.warning(
                    "Gemini API quota/rate limit "
                    "was reached. No further verification "
                    "request was made."
                )

            st.stop()

        st.html('<div class="results-divider"></div>')

        st.markdown(
            '<div class="section-title">'
            '✅ Fact-Check Results'
            '</div>',
            unsafe_allow_html=True
        )

        verified_count = 0

        inaccurate_count = 0

        false_count = 0

        for result in results:

            _, label, _, _ = normalize_status(
                result.get(
                    "status",
                    "VERIFIED"
                )
            )

            if label == "VERIFIED":

                verified_count += 1

            elif label == "INACCURATE / OUTDATED":

                inaccurate_count += 1

            elif label == "FALSE":

                false_count += 1

            result_claim = (

                result.get(
                    "claim",
                    ""
                )
                .strip()
                .lower()
            )

            matched_sources = []

            for item in evidence:

                original_claim = (

                    item["claim"]
                    .strip()
                    .lower()
                )

                if (
                    original_claim
                    == result_claim
                ):

                    matched_sources = (
                        item["sources"]
                    )

                    break

            render_result_card(
                result,
                matched_sources
            )

        st.markdown(
            '<div class="section-title">'
            '📊 Verification Summary'
            '</div>',
            unsafe_allow_html=True
        )

        summary_html = f"""

        <div class="summary-grid" style="
            display:grid;
            grid-template-columns:
                repeat(3, 1fr);

            gap:16px;

            margin-top:10px;
        ">

            <div style="
                padding:24px;

                border-radius:18px;

                background:
                    linear-gradient(
                        145deg,
                        #0b2e1d,
                        #10271e
                    );

                border:
                    1px solid rgba(34,197,94,.25);
            ">

                <div style="
                    color:#86efac;
                    font-size:13px;
                    font-weight:700;
                ">
                    🟢 VERIFIED
                </div>

                <div style="
                    color:#ffffff;
                    font-size:38px;
                    font-weight:800;
                    margin-top:7px;
                ">
                    {verified_count}
                </div>

                <div style="
                    color:#64748b;
                    font-size:12px;
                    margin-top:4px;
                ">
                    Supported by evidence
                </div>

            </div>

            <div style="
                padding:24px;

                border-radius:18px;

                background:
                    linear-gradient(
                        145deg,
                        #33250b,
                        #251d0d
                    );

                border:
                    1px solid rgba(245,158,11,.25);
            ">

                <div style="
                    color:#fcd34d;
                    font-size:13px;
                    font-weight:700;
                ">
                    🟡 INACCURATE / OUTDATED
                </div>

                <div style="
                    color:#ffffff;
                    font-size:38px;
                    font-weight:800;
                    margin-top:7px;
                ">
                    {inaccurate_count}
                </div>

                <div style="
                    color:#64748b;
                    font-size:12px;
                    margin-top:4px;
                ">
                    Needs updated context
                </div>

            </div>

            <div style="
                padding:24px;

                border-radius:18px;

                background:
                    linear-gradient(
                        145deg,
                        #351014,
                        #251015
                    );

                border:
                    1px solid rgba(239,68,68,.25);
            ">

                <div style="
                    color:#fca5a5;
                    font-size:13px;
                    font-weight:700;
                ">
                    🔴 FALSE
                </div>

                <div style="
                    color:#ffffff;
                    font-size:38px;
                    font-weight:800;
                    margin-top:7px;
                ">
                    {false_count}
                </div>

                <div style="
                    color:#64748b;
                    font-size:12px;
                    margin-top:4px;
                ">
                    Contradicted by evidence
                </div>

            </div>

        </div>

        """

        st.html(
            summary_html
        )

        if len(results) == len(claims):

            st.html(f"""
            <div style="
                margin-top:22px;

                padding:17px 20px;

                border-radius:14px;

                background:
                    rgba(34,197,94,.10);

                border:
                    1px solid rgba(34,197,94,.20);

                color:#86efac;

                text-align:center;

                font-weight:650;
            ">
                ✓ Fact-checking completed successfully
                for all {len(claims)} claims.
            </div>
            """)

        else:

            st.warning(
                f"{len(results)} results returned "
                f"for {len(claims)} claims."
            )
