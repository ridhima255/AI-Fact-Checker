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


# =========================================================
# CONFIG
# =========================================================

MODEL = "gemini-3.1-flash-lite"


# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="AI Fact Checker",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# =========================================================
# PREMIUM DARK UI
# =========================================================

st.markdown("""
<style>

/* ========================================================
   GLOBAL
======================================================== */

.stApp {
    background:
        radial-gradient(
            circle at 10% 0%,
            rgba(99,102,241,0.16),
            transparent 28%
        ),
        radial-gradient(
            circle at 90% 5%,
            rgba(139,92,246,0.13),
            transparent 25%
        ),
        #080c14;

    color: #f8fafc;
}

.block-container {
    max-width: 1250px;
    padding: 28px 30px 60px 30px;
}


/* ========================================================
   HERO
======================================================== */

.hero {
    position: relative;
    overflow: hidden;

    padding: 42px 46px;

    border-radius: 28px;

    background:
        linear-gradient(
            135deg,
            #111827 0%,
            #1e1b4b 50%,
            #4c1d95 100%
        );

    border: 1px solid rgba(255,255,255,0.10);

    box-shadow:
        0 25px 70px rgba(0,0,0,0.35);

    margin-bottom: 34px;
}

.hero:after {
    content: "";

    position: absolute;

    width: 260px;
    height: 260px;

    right: -90px;
    top: -100px;

    background:
        radial-gradient(
            circle,
            rgba(129,140,248,0.30),
            transparent 65%
        );

    pointer-events: none;
}

.hero-title {
    position: relative;
    z-index: 2;

    color: #ffffff;

    font-size: 46px;

    font-weight: 850;

    letter-spacing: -1.5px;

    margin: 0;
}

.hero-subtitle {
    position: relative;
    z-index: 2;

    color: #c7d2fe;

    font-size: 17px;

    line-height: 1.65;

    max-width: 820px;

    margin-top: 10px;
}


/* ========================================================
   SECTION TITLE
======================================================== */

.section-title {
    color: #f8fafc;

    font-size: 26px;

    font-weight: 750;

    margin-top: 32px;

    margin-bottom: 18px;
}


/* ========================================================
   HOW IT WORKS
======================================================== */

.info-card {
    min-height: 175px;

    padding: 25px;

    background:
        linear-gradient(
            145deg,
            #111827,
            #151b2b
        );

    border: 1px solid #263044;

    border-radius: 20px;

    box-shadow:
        0 10px 30px rgba(0,0,0,0.22);

    transition: all .2s ease;
}

.info-card:hover {
    transform: translateY(-4px);

    border-color: #6366f1;

    box-shadow:
        0 16px 38px rgba(79,70,229,0.18);
}

.info-icon {
    font-size: 30px;
    margin-bottom: 10px;
}

.info-title {
    color: #ffffff;

    font-size: 18px;

    font-weight: 750;
}

.info-text {
    color: #94a3b8;

    font-size: 14px;

    line-height: 1.6;

    margin-top: 8px;
}


/* ========================================================
   FILE UPLOADER
======================================================== */

[data-testid="stFileUploader"] {
    background: #111827 !important;

    border: 2px dashed #4f46e5 !important;

    border-radius: 20px !important;

    padding: 14px !important;

    box-shadow:
        0 10px 30px rgba(0,0,0,0.20);
}


/* ========================================================
   BUTTON
======================================================== */

.stButton > button {
    width: 100%;

    min-height: 52px;

    border: none !important;

    border-radius: 14px !important;

    background:
        linear-gradient(
            135deg,
            #6366f1,
            #8b5cf6
        ) !important;

    color: #ffffff !important;

    font-size: 16px !important;

    font-weight: 750 !important;

    box-shadow:
        0 10px 28px rgba(99,102,241,0.25);

    transition: all .2s ease;
}

.stButton > button:hover {
    transform: translateY(-2px);

    box-shadow:
        0 15px 35px rgba(99,102,241,0.38);
}


/* ========================================================
   EXPANDER
======================================================== */

[data-testid="stExpander"] {
    background: #111827 !important;

    border: 1px solid #263044 !important;

    border-radius: 18px !important;
}

[data-testid="stExpander"] summary {
    color: #f8fafc !important;
}


/* ========================================================
   TEXT AREA
======================================================== */

textarea {
    background: #0f172a !important;

    color: #e2e8f0 !important;

    border: 1px solid #334155 !important;

    border-radius: 12px !important;
}


/* ========================================================
   ALERTS
======================================================== */

[data-testid="stAlert"] {
    border-radius: 14px !important;
}


/* ========================================================
   METRICS
======================================================== */

[data-testid="stMetric"] {
    background:
        linear-gradient(
            145deg,
            #111827,
            #151b2b
        ) !important;

    border: 1px solid #263044 !important;

    border-radius: 18px !important;

    padding: 20px !important;
}

[data-testid="stMetricLabel"] {
    color: #94a3b8 !important;
}

[data-testid="stMetricValue"] {
    color: #ffffff !important;
}


/* ========================================================
   FOOTER
======================================================== */

.footer {
    text-align: center;

    color: #64748b;

    font-size: 13px;

    margin-top: 55px;

    padding-top: 25px;

    border-top: 1px solid #1e293b;
}


/* ========================================================
   HIDE STREAMLIT BRANDING
======================================================== */

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

header {
    background: transparent !important;
}


/* ========================================================
   MOBILE
======================================================== */

@media (max-width: 768px) {

    .block-container {
        padding: 20px 15px 40px 15px;
    }

    .hero {
        padding: 30px 25px;
    }

    .hero-title {
        font-size: 34px;
    }

    .hero-subtitle {
        font-size: 15px;
    }
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# HERO
# =========================================================

st.html("""
<div class="hero">

    <div class="hero-title">
        🔎 AI Fact Checker
    </div>

    <div class="hero-subtitle">
        Automated fact verification powered by live web evidence.
        Upload a PDF and discover which claims are
        <b>verified, inaccurate/outdated, or false.</b>
    </div>

</div>
""")


# =========================================================
# HOW IT WORKS
# =========================================================

st.markdown(
    '<div class="section-title">How it works</div>',
    unsafe_allow_html=True
)

c1, c2, c3 = st.columns(3)


with c1:

    st.html("""
    <div class="info-card">

        <div class="info-icon">📄</div>

        <div class="info-title">
            1. Upload PDF
        </div>

        <div class="info-text">
            Upload a document containing factual claims,
            statistics, dates, numbers or statements.
        </div>

    </div>
    """)


with c2:

    st.html("""
    <div class="info-card">

        <div class="info-icon">🌐</div>

        <div class="info-title">
            2. Search Live Web
        </div>

        <div class="info-text">
            Relevant live web sources are searched
            to find supporting or contradicting evidence.
        </div>

    </div>
    """)


with c3:

    st.html("""
    <div class="info-card">

        <div class="info-icon">🧠</div>

        <div class="info-title">
            3. Get AI Verdict
        </div>

        <div class="info-text">
            Gemini compares the evidence and gives
            a clear fact-checking verdict for each claim.
        </div>

    </div>
    """)


# =========================================================
# UPLOAD SECTION
# =========================================================

st.markdown(
    '<div class="section-title">📤 Upload your document</div>',
    unsafe_allow_html=True
)

uploaded_file = st.file_uploader(
    "Choose a PDF file",
    type=["pdf"],
    label_visibility="collapsed"
)


# =========================================================
# API KEY
# =========================================================

def get_api_key():

    try:

        if "GEMINI_API_KEY" in st.secrets:

            return st.secrets["GEMINI_API_KEY"]

    except Exception:

        pass

    return os.getenv("GEMINI_API_KEY")


# =========================================================
# GEMINI CLIENT
# =========================================================

def create_client(api_key):

    return genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(
            timeout=60000
        )
    )


# =========================================================
# PDF EXTRACTION
# =========================================================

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


# =========================================================
# CLAIM EXTRACTION
# =========================================================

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


    # -----------------------------------------------------
    # NUMBERED CLAIMS
    # -----------------------------------------------------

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


    # -----------------------------------------------------
    # FALLBACK
    # -----------------------------------------------------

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


    # -----------------------------------------------------
    # REMOVE DUPLICATES
    # -----------------------------------------------------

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


# =========================================================
# SEARCH QUERY
# =========================================================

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


# =========================================================
# WEB SEARCH
# =========================================================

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


# =========================================================
# PARALLEL SEARCH
# =========================================================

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


# =========================================================
# GEMINI VERIFICATION
# =========================================================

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


# =========================================================
# STATUS
# =========================================================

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


# =========================================================
# RESULT CARD
# =========================================================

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
                href="{url}"
                target="_blank"
                style="
                    display:block;
                    color:#93c5fd;
                    text-decoration:none;
                    padding:10px 12px;
                    margin-top:8px;
                    background:#0f172a;
                    border:1px solid #263044;
                    border-radius:10px;
                    font-size:13px;
                "
            >
                🔗 {title}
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


# =========================================================
# MAIN
# =========================================================

if uploaded_file is not None:

    pdf_bytes = uploaded_file.read()


    # =====================================================
    # EXTRACT PDF
    # =====================================================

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


    # =====================================================
    # PDF TEXT
    # =====================================================

    with st.expander(
        "📄 View Extracted PDF Text"
    ):

        st.text_area(
            "PDF content",
            pdf_text,
            height=220,
            label_visibility="collapsed"
        )


    # =====================================================
    # START BUTTON
    # =====================================================

    if st.button(
        "🔎 Extract & Verify Claims",
        type="primary"
    ):


        # =================================================
        # API KEY
        # =================================================

        api_key = get_api_key()


        if not api_key:

            st.error(
                "Gemini API key not found."
            )

            st.stop()


        # =================================================
        # CLIENT
        # =================================================

        try:

            client = create_client(
                api_key
            )

        except Exception as e:

            st.error(
                f"Gemini initialization failed: {e}"
            )

            st.stop()


        # =================================================
        # CLAIM EXTRACTION
        # =================================================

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


        # =================================================
        # CLAIM LIST
        # =================================================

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

                    padding:14px 16px;

                    margin-bottom:9px;

                    border-radius:12px;

                    background:#0f172a;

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


        # =================================================
        # LIVE SEARCH
        # =================================================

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


        # =================================================
        # GEMINI
        # =================================================

        st.markdown(
            '<div class="section-title">'
            '🧠 AI Verification'
            '</div>',
            unsafe_allow_html=True
        )


        st.info(
            "Running one Gemini verification request "
            "for all extracted claims."
        )


        with st.spinner(
            "Comparing claims with web evidence..."
        ):

            results = verify_claims(
                client,
                claims,
                evidence
            )


        # =================================================
        # ERROR
        # =================================================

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


        # =================================================
        # RESULTS
        # =================================================

        st.markdown(
            '<div class="section-title">'
            '✅ Fact-Check Results'
            '</div>',
            unsafe_allow_html=True
        )


        verified_count = 0

        inaccurate_count = 0

        false_count = 0


        # =================================================
        # RESULT CARDS
        # =================================================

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


        # =================================================
        # SUMMARY
        # =================================================

        st.markdown(
            '<div class="section-title">'
            '📊 Verification Summary'
            '</div>',
            unsafe_allow_html=True
        )


        summary_html = f"""

        <div style="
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


        # =================================================
        # COMPLETION
        # =================================================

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


# =========================================================
# FOOTER
# =========================================================

st.html("""
<div class="footer">

    🔎 AI Fact Checker
    &nbsp; • &nbsp;
    Live Web Evidence
    &nbsp; • &nbsp;
    AI-Powered Verification

</div>
""")