import os
import anthropic
import streamlit as st

CRITERIA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "criteria.md")
MODEL = "claude-sonnet-4-6"
RESEARCH_MODEL = "claude-haiku-4-5-20251001"

HOUSEHOLD_NAMES = {
    "google", "meta", "facebook", "netflix", "stripe", "grab", "mckinsey", "bain",
    "goldman sachs", "visa", "mastercard", "jpmorgan", "jp morgan", "shopee", "sea",
    "bytedance", "tiktok", "airwallex", "amazon", "apple", "microsoft", "linkedin",
    "uber", "salesforce", "oracle", "adobe", "airbnb", "twitter", "x",
    "lazada", "tokopedia", "gojek", "goto", "dbs", "ocbc", "uob", "hsbc",
}


@st.cache_data
def load_criteria() -> str:
    with open(CRITERIA_PATH, "r") as f:
        return f.read()


def is_household_name(company: str) -> bool:
    return company.strip().lower() in HOUSEHOLD_NAMES


def research_company(company: str) -> str:
    client = anthropic.Anthropic()
    response = client.messages.create(
        model=RESEARCH_MODEL,
        max_tokens=600,
        system=(
            "You are a research assistant evaluating a company for a job application. "
            "Search for independent information — prioritise LinkedIn employee profiles, Crunchbase, "
            "Tracxn, news articles, and third-party directories over the company's own website.\n\n"
            "Return findings in 5 bullet points covering:\n"
            "- Funding stage (seed/Series A/B/C/profitable/bootstrapped) — source it\n"
            "- Founding team: names, background, prior companies, first-time or serial founder\n"
            "- Headcount and team composition — check LinkedIn employee count, note if workforce is offshore\n"
            "- Growth signals or red flags from independent sources\n"
            "- Founder location and whether it matches the job's stated location\n\n"
            "For each bullet, note if the information comes only from the company's own materials "
            "(flag as \"unverified — company-stated only\"). If search results are dominated by the "
            "company's own website with no independent sources, say so explicitly — do not present "
            "company marketing language as verified fact."
        ),
        tools=[{"type": "web_search_20260209", "name": "web_search", "max_uses": 2, "allowed_callers": ["direct"]}],
        messages=[{"role": "user", "content": f'Research the company "{company}".'}],
    )
    return "\n".join(block.text for block in response.content if block.type == "text")


def score_jd(payload: str, criteria: str) -> str:
    client = anthropic.Anthropic()
    response = client.messages.create(
        model=MODEL,
        max_tokens=2000,
        system=criteria,
        messages=[{"role": "user", "content": f"Evaluate this job description:\n\n{payload}"}],
    )
    return response.content[0].text


# ── Session state init ───────────────────────────────────────────────────────

if "research_done" not in st.session_state:
    st.session_state["research_done"] = False
if "research_edit" not in st.session_state:
    st.session_state["research_edit"] = ""

# ── Layout ───────────────────────────────────────────────────────────────────

st.set_page_config(page_title="JD Scorer", layout="wide")
st.title("JD Scorer")
st.caption("Paste a job description and get an Apply / Maybe / NGTA verdict against your criteria.")

criteria = load_criteria()

col1, col2, col3 = st.columns(3)
with col1:
    company = st.text_input("Company *")
with col2:
    role = st.text_input("Role *")
with col3:
    location = st.text_input("Location *")

col4, col5 = st.columns(2)
with col4:
    job_link = st.text_input("Job link")
with col5:
    salary = st.text_input("Salary (if stated in JD)")

additional_context = st.text_area(
    "Additional context for scorer",
    placeholder="e.g., company recently announced acquisition, referred by [name], prioritise AI-native angle",
    height=80,
)

jd = st.text_area("Job description", height=400, placeholder="Paste the full JD here...")

# ── Step 1: Company research ─────────────────────────────────────────────────

if company.strip() and is_household_name(company):
    st.info(f"**{company.strip()}** is a household name — skipping company research.")

elif company.strip():
    if st.button("Research Company", type="secondary"):
        with st.spinner(f"Researching {company.strip()}..."):
            result = research_company(company.strip())
        st.session_state["research_edit"] = result
        st.session_state["research_done"] = True

    if st.session_state["research_done"]:
        st.text_area(
            "Company research (edit before scoring if needed)",
            key="research_edit",
            height=200,
        )

# ── Step 2: Score ────────────────────────────────────────────────────────────

if st.button("Score JD", type="primary"):
    missing = [f for f, v in [("Company", company), ("Role", role), ("Location", location)] if not v.strip()]
    if missing:
        st.warning(f"Required fields missing: {', '.join(missing)}")
    elif not jd.strip():
        st.warning("Paste a job description first.")
    else:
        if not company.strip():
            st.warning("No company name provided — skipping company research.")

        research_text = st.session_state.get("research_edit", "").strip()
        research_section = f"\n--- COMPANY RESEARCH ---\n{research_text}\n" if research_text else ""

        payload = (
            f"Company: {company.strip()}\n"
            f"Role: {role.strip()}\n"
            f"Location: {location.strip()}\n"
            f"Job link: {job_link.strip()}\n"
            f"Salary stated: {salary.strip()}\n"
            f"Additional context: {additional_context.strip()}\n"
            f"{research_section}"
            f"\n--- JOB DESCRIPTION ---\n{jd.strip()}"
        )

        with st.spinner("Scoring..."):
            result = score_jd(payload, criteria)

        st.divider()
        st.subheader(f"{company.strip()} — {role.strip()}")

        verdict_line = next((line for line in result.splitlines() if line.startswith("**VERDICT")), None)
        if verdict_line:
            if "APPLY" in verdict_line:
                st.success(verdict_line.replace("**", ""))
            elif "NGTA" in verdict_line:
                st.error(verdict_line.replace("**", ""))
            else:
                st.warning(verdict_line.replace("**", ""))

        st.markdown(result)
