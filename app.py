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

MODEL = "gemini-3.1-flash-lite"  # Final verification model

st.set_page_config(
    page_title="AI Fact Checker",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="collapsed"
)
st.markdown("""
<style>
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
.section-title {
    color: #f8fafc;

    font-size: 26px;

    font-weight: 750;

    margin-top: 32px;

    margin-bottom: 18px;
}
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

[data-testid="stFileUploader"] {
    background: #111827 !important;

    border: 2px dashed #4f46e5 !important;

    border-radius: 20px !important;

    padding: 14px !important;

    box-shadow:
        0 10px 30px rgba(0,0,0,0.20);
}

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

[data-testid="stExpander"] {
    background: #111827 !important;

    border: 1px solid #263044 !important;

    border-radius: 18px !important;
}

[data-testid="stExpander"] summary {
    color: #f8fafc !important;
}

textarea {
    background: #0f172a !important;

    color: #e2e8f0 !important;

    border: 1px solid #334155 !important;

    border-radius: 12px !important;
}

[data-testid="stAlert"] {
    border-radius: 14px !important;
}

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

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

header {
    background: transparent !important;
}

@media (max-width: 768px) {

    .block-container {
        padding: 20px 15px 40px 15px;
    }
}

</style>
""", unsafe_allow_html=True)

with c2:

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

            st.stop()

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

st.html("""
<div class="footer">

    🔎 AI Fact Checker
    &nbsp; • &nbsp;
    Live Web Evidence
    &nbsp; • &nbsp;
    AI-Powered Verification

</div>
""")