
"""
LTM Health Insurance Claim Assistant — Streamlit Frontend
Red & White professional theme with full claim workflow UI.
"""
import streamlit as st
import requests
import json
import uuid
from datetime import datetime

# ── PAGE CONFIG ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="LTM Insurance Claim Assistant",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

API = "http://127.0.0.1:8000"

# ── CUSTOM CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=DM+Serif+Display:ital@0;1&display=swap');

* { font-family: 'DM Sans', sans-serif; }
html, body, [class*="css"] { background: #fff; }
.stApp { background: #fafafa; }
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 1.2rem 2rem 2rem; max-width: 1440px; }

/* ── Hero Header ── */
.hero-header {
    background: linear-gradient(135deg, #c0392b 0%, #e74c3c 45%, #c0392b 100%);
    border-radius: 18px;
    padding: 26px 36px;
    margin-bottom: 22px;
    box-shadow: 0 8px 28px rgba(192,57,43,0.35);
    position: relative;
    overflow: hidden;
}
.hero-header::before {
    content: '';
    position: absolute; top: -60px; right: -40px;
    width: 260px; height: 260px;
    background: rgba(255,255,255,0.07);
    border-radius: 50%;
}
.hero-header::after {
    content: '';
    position: absolute; bottom: -80px; right: 120px;
    width: 200px; height: 200px;
    background: rgba(255,255,255,0.04);
    border-radius: 50%;
}
.hero-title {
    font-family: 'DM Serif Display', serif;
    font-size: 2.1rem; font-weight: 400; color: white;
    margin: 0; letter-spacing: -0.3px; line-height: 1.2;
}
.hero-subtitle {
    font-size: 0.95rem; color: rgba(255,255,255,0.82);
    margin: 5px 0 0;
}
.hero-badges {
    display: flex; gap: 8px; margin-top: 14px; flex-wrap: wrap;
}
.badge {
    background: rgba(255,255,255,0.15);
    border: 1px solid rgba(255,255,255,0.3);
    border-radius: 20px; padding: 4px 14px;
    font-size: 0.76rem; color: white; font-weight: 600;
    letter-spacing: 0.3px;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: #1a0a09 !important;
}
[data-testid="stSidebar"] * { color: #f0f0f0 !important; }
[data-testid="stSidebar"] .stMarkdown h3 {
    color: #e74c3c !important;
    font-size: 1.2rem;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    margin-bottom: 10px;
}
[data-testid="stSidebar"] .stMarkdown h4 {
    color: #e88080 !important;
}

/* ── Buttons ── */
div.stButton > button {
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-size: 0.86rem !important;
    padding: 9px 14px !important;
    border: none !important;
    transition: all 0.18s ease !important;
    width: 100% !important;
}
[data-testid="stSidebar"] div.stButton > button,
[data-testid="stSidebar"] div.stButton > button p {
    color: #000000 !important;
}
div.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 5px 18px rgba(0,0,0,0.18) !important;
}

/* ── Chat bubbles ── */
.chat-user {
    background: linear-gradient(135deg, #c0392b, #e74c3c);
    color: white;
    border-radius: 18px 18px 4px 18px;
    padding: 12px 18px;
    margin: 5px 0;
    max-width: 72%;
    margin-left: auto;
    box-shadow: 0 2px 10px rgba(192,57,43,0.25);
    font-size: 0.91rem;
    line-height: 1.5;
}
.chat-bot {
    background: white;
    color: #1a1a1a;
    border-radius: 18px 18px 18px 4px;
    padding: 14px 18px;
    margin: 5px 0;
    max-width: 82%;
    box-shadow: 0 2px 12px rgba(0,0,0,0.07);
    border-left: 3px solid #e74c3c;
    font-size: 0.91rem;
    line-height: 1.6;
}
.chat-wrap { display: flex; flex-direction: column; gap: 2px; }

/* ── Cards ── */
.info-card {
    background: white;
    border-radius: 14px;
    padding: 18px 22px;
    box-shadow: 0 2px 14px rgba(0,0,0,0.07);
    margin-bottom: 14px;
    border-left: 4px solid #e74c3c;
}
.policy-card {
    background: linear-gradient(135deg, #1a0a09 0%, #2d0f0d 100%);
    border-radius: 16px;
    padding: 22px 26px;
    color: white;
    margin-bottom: 16px;
    box-shadow: 0 6px 24px rgba(192,57,43,0.3);
    border: 1px solid rgba(231,76,60,0.3);
}
.policy-card .card-label { font-size: 0.7rem; color: rgba(255,255,255,0.55); text-transform: uppercase; letter-spacing: 1px; margin-bottom: 2px; }
.policy-card .card-value { font-size: 0.95rem; color: white; font-weight: 600; margin-bottom: 12px; }
.policy-card .card-title { font-family: 'DM Serif Display', serif; font-size: 1.4rem; color: white; margin-bottom: 16px; }
.policy-badge {
    display: inline-block;
    padding: 4px 14px;
    border-radius: 20px;
    font-size: 0.76rem;
    font-weight: 700;
    margin-right: 6px;
}
.badge-active { background: rgba(46,213,115,0.2); color: #2ed573; border: 1px solid #2ed573; }
.badge-inactive { background: rgba(255,71,87,0.2); color: #ff4757; border: 1px solid #ff4757; }

/* ── Company cards ── */
.company-card {
    background: white;
    border-radius: 14px;
    padding: 18px;
    box-shadow: 0 2px 12px rgba(0,0,0,0.06);
    border-top: 4px solid #e74c3c;
    text-align: center;
    transition: transform 0.18s;
    height: 100%;
}
.company-card:hover { transform: translateY(-3px); box-shadow: 0 8px 22px rgba(0,0,0,0.1); }
.company-name { font-size: 0.98rem; font-weight: 700; color: #c0392b; margin: 8px 0 4px; }
.company-stat { font-size: 0.78rem; color: #555; margin: 3px 0; }

/* ── Claim summary card ── */
.claim-summary {
    background: linear-gradient(135deg, #1a0a09 0%, #2d0f0d 100%);
    border-radius: 16px;
    padding: 24px;
    color: white;
    box-shadow: 0 6px 24px rgba(192,57,43,0.3);
    border: 1px solid rgba(231,76,60,0.25);
}
.app-no {
    font-family: 'DM Serif Display', serif;
    font-size: 1.6rem;
    color: #e74c3c;
    letter-spacing: 2px;
}
.status-pill {
    display: inline-block;
    padding: 6px 18px;
    border-radius: 20px;
    font-size: 0.8rem;
    font-weight: 700;
    letter-spacing: 0.5px;
}
.status-under_review { background: rgba(241,196,15,0.2); color: #f1c40f; border: 1px solid #f1c40f; }
.status-approved { background: rgba(46,213,115,0.2); color: #2ed573; border: 1px solid #2ed573; }
.status-rejected { background: rgba(255,71,87,0.2); color: #ff4757; border: 1px solid #ff4757; }
.status-docs_pending { background: rgba(255,165,0,0.2); color: orange; border: 1px solid orange; }
.status-payment_processed { background: rgba(0,210,211,0.2); color: #00d2d3; border: 1px solid #00d2d3; }

/* ── Section title ── */
.section-title {
    font-size: 1rem; font-weight: 700; color: #c0392b;
    display: flex; align-items: center; gap: 8px;
    padding-bottom: 8px;
    border-bottom: 2px solid #fdecea;
    margin-bottom: 14px;
}

/* ── Metric tiles ── */
.metric-tile {
    background: white;
    border-radius: 12px;
    padding: 16px 18px;
    box-shadow: 0 2px 10px rgba(0,0,0,0.06);
    text-align: center;
    border-bottom: 3px solid #e74c3c;
}
.metric-tile .m-label { font-size: 0.72rem; color: #888; text-transform: uppercase; letter-spacing: 1px; }
.metric-tile .m-value { font-size: 1.5rem; font-weight: 700; color: #c0392b; margin: 4px 0 0; }

/* ── Input ── */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea {
    border-radius: 10px !important;
    border: 1.5px solid #e0e0e0 !important;
    font-family: 'DM Sans', sans-serif !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: #e74c3c !important;
    box-shadow: 0 0 0 2px rgba(231,76,60,0.12) !important;
}

/* ── Expander ── */
.streamlit-expanderHeader {
    background: #fdecea !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    color: #c0392b !important;
}

/* ── Alerts ── */
.stSuccess { border-left: 4px solid #2ed573 !important; }
.stWarning { border-left: 4px solid #f1c40f !important; }
.stError { border-left: 4px solid #e74c3c !important; }

/* scrollbar */
::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: #f0f0f0; }
::-webkit-scrollbar-thumb { background: #e74c3c; border-radius: 4px; }
</style>
""", unsafe_allow_html=True)


# ── SESSION STATE ─────────────────────────────────────────────────────────────
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "messages" not in st.session_state:
    st.session_state.messages = []
if "stage" not in st.session_state:
    st.session_state.stage = "GREETING"
if "employee_data" not in st.session_state:
    st.session_state.employee_data = None
if "claim_data" not in st.session_state:
    st.session_state.claim_data = None
if "application_no" not in st.session_state:
    st.session_state.application_no = None
if "active_tab" not in st.session_state:
    st.session_state.active_tab = "chat"
if "bill_text" not in st.session_state:
    st.session_state.bill_text = None
if "greeted" not in st.session_state:
    st.session_state.greeted = False


# ── API HELPERS ───────────────────────────────────────────────────────────────
def send_message(message: str, bill_text: str = None) -> dict:
    try:
        r = requests.post(f"{API}/chat", json={
            "session_id": st.session_state.session_id,
            "message": message,
            "uploaded_bill_text": bill_text,
        }, timeout=120)
        if r.status_code == 200:
            return r.json()
        return {"response": f"API error: {r.status_code}", "stage": st.session_state.stage}
    except requests.ConnectionError:
        return {
            "response": "⚠️ **Backend not connected.** Make sure the FastAPI server is running:\n```\ncd ltm-insurance-assistant\nuvicorn backend.main:app --reload\n```",
            "stage": st.session_state.stage
        }
    except Exception as e:
        return {"response": f"Error: {str(e)}", "stage": st.session_state.stage}


def get_claim_from_api(app_no: str) -> dict | None:
    try:
        r = requests.get(f"{API}/claim/track/{app_no}", timeout=30)
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return None


def get_companies_from_api() -> dict:
    try:
        r = requests.get(f"{API}/companies/", timeout=30)
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return {}


def upload_bill_to_api(uploaded_file) -> dict | None:
    try:
        r = requests.post(
            f"{API}/upload/bill",
            files={"file": (uploaded_file.name, uploaded_file.read(), "application/pdf")},
            timeout=60,
        )
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return None


def handle_send(user_input: str, bill_text: str = None):
    if not user_input.strip():
        return
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.spinner("Processing..."):
        result = send_message(user_input, bill_text)
    bot_response = result.get("response", "")
    st.session_state.messages.append({"role": "assistant", "content": bot_response})
    st.session_state.stage = result.get("stage", st.session_state.stage)
    if result.get("employee_data"):
        st.session_state.employee_data = result["employee_data"]
    if result.get("claim_data"):
        st.session_state.claim_data = result["claim_data"]
    if result.get("application_no"):
        st.session_state.application_no = result["application_no"]
    st.session_state.bill_text = None


# ── HERO HEADER ───────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero-header">
  <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:16px;">
    <div>
      <div class="hero-title">🏥 LTM Health Insurance Claim Assistant</div>
      <div class="hero-subtitle">AI-Powered Claim Processing · Powered by Mistral + LangChain + RAG</div>
      <div class="hero-badges">
        <span class="badge">⚡ Multi-turn AI</span>
        <span class="badge">📋 3 Insurers</span>
        <span class="badge">🔍 RAG Enabled</span>
        <span class="badge">🧠 Memory</span>
        <span class="badge">📊 Fraud Detection</span>
      </div>
    </div>
    <div style="text-align:right; color:rgba(255,255,255,0.7); font-size:0.82rem;">
      <div style="font-size:1.5rem; font-weight:700; color:white;">LTM</div>
      <div>Employee Benefits Portal</div>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

# ── SIDEBAR ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🧭 Navigation")

    if st.button("💬 Claim Chat", use_container_width=True):
        st.session_state.active_tab = "chat"
    if st.button("🏢 Insurance Companies", use_container_width=True):
        st.session_state.active_tab = "companies"
    if st.button("📊 Track My Claim", use_container_width=True):
        st.session_state.active_tab = "track"
    if st.button("📁 My Claims History", use_container_width=True):
        st.session_state.active_tab = "history"
    if st.button("❓ Policy FAQ", use_container_width=True):
        st.session_state.active_tab = "faq"

    st.markdown("---")
    st.markdown("### ⚡ Quick Actions")
    if st.button("🆕 New Claim", use_container_width=True):
        handle_send("I want to file a new insurance claim")
        st.session_state.active_tab = "chat"
        st.rerun()
    if st.button("📋 Check Policy", use_container_width=True):
        handle_send("Show me my policy details")
        st.session_state.active_tab = "chat"
        st.rerun()
    if st.button("📞 Contact HR", use_container_width=True):
        handle_send("How do I contact HR for insurance queries?")
        st.session_state.active_tab = "chat"
        st.rerun()

    st.markdown("---")
    st.markdown("### 📌 Current Session")
    if st.session_state.employee_data:
        emp = st.session_state.employee_data
        st.markdown(f"**👤 {emp.get('name')}**")
        st.markdown(f"🏢 {emp.get('department')}")
        st.markdown(f"🏥 {emp.get('insurance_company')}")
        st.markdown(f"📋 `{emp.get('policy_no')}`")
    else:
        st.markdown("*No employee identified yet*")

    if st.session_state.application_no:
        st.markdown("---")
        st.markdown("### ✅ Latest Claim")
        st.markdown(f"**`{st.session_state.application_no}`**")
        st.markdown("Status: **UNDER REVIEW**")

    st.markdown("---")
    if st.button("🔄 Reset Session", use_container_width=True):
        for k in ["session_id", "messages", "stage", "employee_data", "claim_data",
                  "application_no", "greeted", "bill_text"]:
            if k in st.session_state:
                del st.session_state[k]
        st.rerun()

    st.markdown("---")
    st.markdown("### 🏥 Insurer Helplines")
    st.markdown("""
    **NIVABUPA**  
    📞 1800-209-5858  
    **STAR HEALTH**  
    📞 1800-425-2255  
    **CGTLI**  
    📞 1800-102-4488  
    """)
    st.markdown("---")
    st.markdown("<div style='font-size:0.72rem;color:#888;'>LTM HR Insurance<br>hr-insurance@ltm.com<br>080-4001-5000 Ext 2034</div>", unsafe_allow_html=True)


# ── MAIN TABS ─────────────────────────────────────────────────────────────────

# ─── TAB: CHAT ────────────────────────────────────────────────────────────────
if st.session_state.active_tab == "chat":
    col_chat, col_right = st.columns([3, 1])

    with col_chat:
        # Auto-greeting
        if not st.session_state.greeted:
            with st.spinner("Connecting to assistant..."):
                result = send_message("Hello")
            st.session_state.messages.append({"role": "assistant", "content": result.get("response", "")})
            st.session_state.stage = result.get("stage", "IDENTIFY_EMPLOYEE")
            st.session_state.greeted = True

        # Chat container
        st.markdown('<div class="section-title">💬 Chat with your Claims Assistant</div>', unsafe_allow_html=True)
        chat_container = st.container(height=460, border=False)
        with chat_container:
            st.markdown('<div class="chat-wrap">', unsafe_allow_html=True)
            for msg in st.session_state.messages:
                if msg["role"] == "user":
                    st.markdown(f'<div class="chat-user">{msg["content"]}</div>', unsafe_allow_html=True)
                else:
                    content = msg["content"].replace("\n", "<br>")
                    st.markdown(f'<div class="chat-bot">{content}</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        # Bill upload
        uploaded_bill = None
        with st.expander("📎 Attach Hospital Bill (PDF)", expanded=False):
            uploaded_file = st.file_uploader("Upload hospital bill PDF", type=["pdf"], label_visibility="collapsed")
            if uploaded_file:
                with st.spinner("Reading bill..."):
                    result_upload = upload_bill_to_api(uploaded_file)
                    if result_upload:
                        st.session_state.bill_text = result_upload.get("full_text", "")
                        extracted = result_upload.get("extracted_fields", {})
                        st.success(f"✅ Bill read successfully!")
                        if extracted.get("total_bill_amount"):
                            st.info(f"💰 Detected amount: ₹{float(extracted['total_bill_amount']):,.2f}")
                        if extracted.get("hospital_name"):
                            st.info(f"🏥 Hospital: {extracted['hospital_name']}")
                    else:
                        st.warning("Could not auto-extract from PDF. Attaching raw text.")

        # Input
        with st.form("chat_form", clear_on_submit=True):
            c1, c2 = st.columns([5, 1])
            with c1:
                user_input = st.text_input(
                    "Message",
                    placeholder="Type your message or Employee ID (e.g. LTM001)...",
                    label_visibility="collapsed",
                )
            with c2:
                submitted = st.form_submit_button("Send ➤", use_container_width=True)

        if submitted and user_input.strip():
            handle_send(user_input, st.session_state.bill_text)
            st.rerun()

        # Quick reply chips
        st.markdown("**Quick Replies:**")
        q_cols = st.columns(4)
        quick_replies = [
            ("🆕 New Claim", "I want to file a new claim"),
            ("📋 My Policy", "Show my policy details"),
            ("📊 Track Claim", "I want to track my existing claim"),
            ("❓ What's covered?", "What does my insurance cover?"),
        ]
        for i, (label, msg) in enumerate(quick_replies):
            with q_cols[i]:
                if st.button(label, key=f"qr_{i}", use_container_width=True):
                    handle_send(msg)
                    st.rerun()

    with col_right:
        # Employee card (if identified)
        if st.session_state.employee_data:
            emp = st.session_state.employee_data
            company_colors = {"NIVABUPA": "#E31E24", "STAR-HEALTH": "#FDB913", "CGTLI": "#00A651"}
            c = company_colors.get(emp.get("insurance_company", ""), "#e74c3c")
            st.markdown(f"""
            <div class="policy-card">
              <div class="card-title">🪪 Policy Card</div>
              <div class="card-label">Employee</div>
              <div class="card-value">{emp.get('name')}</div>
              <div class="card-label">Employee ID</div>
              <div class="card-value">{emp.get('employee_id')}</div>
              <div class="card-label">Insurance</div>
              <div class="card-value" style="color:#e74c3c;">{emp.get('insurance_company')}</div>
              <div class="card-label">Policy No</div>
              <div class="card-value" style="font-family:monospace;font-size:0.85rem;">{emp.get('policy_no')}</div>
              <div class="card-label">Sum Insured</div>
              <div class="card-value" style="color:#2ed573;font-size:1.1rem;">₹{emp.get('sum_insured', 0):,}</div>
              <span class="policy-badge badge-active">✅ ACTIVE</span>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="info-card">
              <div style="text-align:center;padding:20px 0;">
                <div style="font-size:2.5rem;">🏥</div>
                <div style="font-weight:600;color:#c0392b;margin-top:10px;">Policy Card</div>
                <div style="font-size:0.82rem;color:#888;margin-top:6px;">Enter Employee ID to view your policy details</div>
              </div>
            </div>
            """, unsafe_allow_html=True)

        # Latest claim
        if st.session_state.application_no:
            claim = st.session_state.claim_data or {}
            st.markdown(f"""
            <div class="claim-summary" style="margin-top:10px;">
              <div style="font-size:0.7rem;color:rgba(255,255,255,0.5);text-transform:uppercase;letter-spacing:1.5px;">Latest Claim</div>
              <div class="app-no" style="margin:6px 0;">{st.session_state.application_no}</div>
              <span class="status-pill status-under_review">⏳ UNDER REVIEW</span>
              <div style="margin-top:12px;font-size:0.82rem;color:rgba(255,255,255,0.7);">
                Est. Payout: <strong style="color:#2ed573;">₹{float(claim.get('estimated_payout', 0)):,.0f}</strong>
              </div>
            </div>
            """, unsafe_allow_html=True)

        # Stage indicator
        st.markdown("---")
        stages = ["GREETING", "IDENTIFY_EMPLOYEE", "SHOW_POLICY_CARD", "COLLECT_CLAIM_DETAILS", "REVIEW_AND_SUBMIT", "CLAIM_SUBMITTED"]
        stage_labels = {
            "GREETING": "👋 Welcome",
            "IDENTIFY_EMPLOYEE": "🪪 Verify ID",
            "SHOW_POLICY_CARD": "📋 Policy Check",
            "COLLECT_CLAIM_DETAILS": "📝 Claim Details",
            "REVIEW_AND_SUBMIT": "✅ Review",
            "CLAIM_SUBMITTED": "🎉 Submitted",
        }
        current = st.session_state.stage
        st.markdown("**Claim Progress**")
        for s in stages:
            if s == current:
                st.markdown(f"🔴 **{stage_labels.get(s, s)}**")
            elif stages.index(s) < stages.index(current) if current in stages else False:
                st.markdown(f"✅ ~~{stage_labels.get(s, s)}~~")
            else:
                st.markdown(f"⬜ {stage_labels.get(s, s)}")


# ─── TAB: COMPANIES ───────────────────────────────────────────────────────────
elif st.session_state.active_tab == "companies":
    st.markdown('<div class="section-title">🏢 LTM Insurance Partners</div>', unsafe_allow_html=True)

    companies = {
        "NIVABUPA": {
            "full_name": "Niva Bupa Health Insurance",
            "icon": "🔴",
            "color": "#E31E24",
            "helpline": "1800-209-5858",
            "network": "10,000+",
            "settlement_ratio": "91.6%",
            "pre_existing_wait": "3 years",
            "strengths": ["Large hospital network", "Quick cashless (2-4 hrs)", "No ICU sub-limits"],
            "prefix": "N-",
            "post_hosp": "60 days",
            "claim_window": "15 days",
        },
        "STAR-HEALTH": {
            "full_name": "Star Health & Allied Insurance",
            "icon": "⭐",
            "color": "#FDB913",
            "helpline": "1800-425-2255",
            "network": "14,000+",
            "settlement_ratio": "88.4%",
            "pre_existing_wait": "4 years",
            "strengths": ["Largest network in India", "OPD benefit ₹5,000/yr", "Auto sum insured recharge"],
            "prefix": "S-",
            "post_hosp": "60 days",
            "claim_window": "15 days",
        },
        "CGTLI": {
            "full_name": "Care Group & Total Life Insurance",
            "icon": "💚",
            "color": "#00A651",
            "helpline": "1800-102-4488",
            "network": "8,500+",
            "settlement_ratio": "93.2%",
            "pre_existing_wait": "2 years",
            "strengths": ["Shortest PED wait (2 yrs)", "Mental health coverage", "AYUSH 25% SI", "International emergency"],
            "prefix": "C-",
            "post_hosp": "90 days",
            "claim_window": "20 days",
        },
    }

    # Metrics row
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown('<div class="metric-tile"><div class="m-label">Insurance Partners</div><div class="m-value">3</div></div>', unsafe_allow_html=True)
    with m2:
        st.markdown('<div class="metric-tile"><div class="m-label">Total Network Hospitals</div><div class="m-value">32,500+</div></div>', unsafe_allow_html=True)
    with m3:
        st.markdown('<div class="metric-tile"><div class="m-label">Avg Settlement Ratio</div><div class="m-value">91.1%</div></div>', unsafe_allow_html=True)
    with m4:
        st.markdown('<div class="metric-tile"><div class="m-label">LTM Employees Covered</div><div class="m-value">500+</div></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    cols = st.columns(3)
    for i, (name, info) in enumerate(companies.items()):
        with cols[i]:
            st.markdown(f"""
            <div class="company-card">
              <div style="font-size:2.8rem;">{info['icon']}</div>
              <div class="company-name">{name}</div>
              <div style="font-size:0.78rem;color:#777;margin-bottom:10px;">{info['full_name']}</div>
              <div style="background:#fdecea;border-radius:8px;padding:8px 12px;margin:8px 0;">
                <div class="company-stat">📋 Policy Prefix: <strong>{info['prefix']}</strong></div>
                <div class="company-stat">🏥 Network: <strong>{info['network']}</strong> hospitals</div>
                <div class="company-stat">✅ Settlement: <strong>{info['settlement_ratio']}</strong></div>
                <div class="company-stat">⏳ PED Wait: <strong>{info['pre_existing_wait']}</strong></div>
                <div class="company-stat">📅 Post-Hosp: <strong>{info['post_hosp']}</strong></div>
                <div class="company-stat">📝 Claim Window: <strong>{info['claim_window']}</strong></div>
              </div>
              <div style="text-align:left;margin-top:8px;">
            """, unsafe_allow_html=True)
            for strength in info["strengths"]:
                st.markdown(f"✦ {strength}")
            st.markdown(f"""
              </div>
              <div style="margin-top:12px;padding:8px;background:#1a0a09;border-radius:8px;color:white;font-size:0.78rem;">
                📞 <strong>{info['helpline']}</strong>
              </div>
            </div>
            """, unsafe_allow_html=True)

    # Comparison table
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-title">📊 Feature Comparison</div>', unsafe_allow_html=True)
    import pandas as pd
    comparison_data = {
        "Feature": ["Network Hospitals", "Claim Settlement Ratio", "Pre-Existing Wait", "Post-Hospitalization", "Claim Window", "OPD Benefit", "Mental Health", "International Cover", "Processing Time"],
        "NIVABUPA": ["10,000+", "91.6%", "3 years", "60 days", "15 days", "❌", "Partial", "❌", "30 days"],
        "STAR-HEALTH": ["14,000+", "88.4%", "4 years", "60 days", "15 days", "₹5,000/yr ✅", "Hospitalization", "❌", "7-14 days"],
        "CGTLI": ["8,500+", "93.2%", "2 years ⭐", "90 days ⭐", "20 days", "❌", "₹50,000/yr ✅", "₹5L ✅", "15 days"],
    }
    df = pd.DataFrame(comparison_data).set_index("Feature")
    st.dataframe(df, use_container_width=True, height=340)


# ─── TAB: TRACK CLAIM ─────────────────────────────────────────────────────────
elif st.session_state.active_tab == "track":
    st.markdown('<div class="section-title">📊 Track Your Insurance Claim</div>', unsafe_allow_html=True)

    col_form, col_result = st.columns([1, 2])

    with col_form:
        st.markdown("""
        <div class="info-card">
          <div style="font-size:0.9rem;font-weight:600;color:#c0392b;margin-bottom:12px;">Enter Claim Details</div>
        """, unsafe_allow_html=True)

        track_input = st.text_input("Application Number", placeholder="e.g. LTM-CLM-260327-1234", label_visibility="visible")
        or_emp = st.text_input("OR Employee ID", placeholder="e.g. LTM001", label_visibility="visible")

        track_btn = st.button("🔍 Track Claim", use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("""
        <div style="background:#fdecea;border-radius:10px;padding:12px 16px;margin-top:12px;font-size:0.82rem;">
        <strong style="color:#c0392b;">📌 Tip:</strong> Your Application Number was shown after claim submission and starts with <code>LTM-CLM-</code>
        </div>
        """, unsafe_allow_html=True)

    with col_result:
        if track_btn:
            if track_input.strip():
                with st.spinner("Fetching claim details..."):
                    claim = get_claim_from_api(track_input.strip())
                if claim:
                    status = claim.get("status", "UNDER_REVIEW").lower().replace(" ", "_")
                    cd = claim.get("claim_details", {})
                    agent = claim.get("assigned_agent", {})
                    payout = claim.get("payout_breakdown", {})

                    st.markdown(f"""
                    <div class="claim-summary">
                      <div style="font-size:0.7rem;color:rgba(255,255,255,0.5);text-transform:uppercase;letter-spacing:1.5px;">Application Number</div>
                      <div class="app-no">{claim.get('application_no')}</div>
                      <div style="margin:10px 0;">
                        <span class="status-pill status-{status}">{claim.get('status', 'UNDER_REVIEW')}</span>
                      </div>
                      <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:16px;font-size:0.84rem;">
                        <div>
                          <div style="color:rgba(255,255,255,0.5);font-size:0.7rem;text-transform:uppercase;letter-spacing:1px;">Employee</div>
                          <div style="color:white;font-weight:600;">{claim.get('employee_name')}</div>
                        </div>
                        <div>
                          <div style="color:rgba(255,255,255,0.5);font-size:0.7rem;text-transform:uppercase;letter-spacing:1px;">Insurer</div>
                          <div style="color:#e74c3c;font-weight:600;">{claim.get('insurance_company')}</div>
                        </div>
                        <div>
                          <div style="color:rgba(255,255,255,0.5);font-size:0.7rem;text-transform:uppercase;letter-spacing:1px;">Est. Payout</div>
                          <div style="color:#2ed573;font-weight:700;font-size:1.1rem;">₹{float(claim.get('estimated_payout', 0)):,.2f}</div>
                        </div>
                        <div>
                          <div style="color:rgba(255,255,255,0.5);font-size:0.7rem;text-transform:uppercase;letter-spacing:1px;">Submitted</div>
                          <div style="color:white;">{claim.get('submitted_at', '')[:10]}</div>
                        </div>
                      </div>
                    </div>
                    """, unsafe_allow_html=True)

                    st.markdown("<br>", unsafe_allow_html=True)
                    d1, d2 = st.columns(2)
                    with d1:
                        st.markdown(f"""
                        <div class="info-card">
                          <strong style="color:#c0392b;">🏥 Hospitalization Details</strong><br><br>
                          <b>Patient:</b> {cd.get('patient_name', 'N/A')}<br>
                          <b>Hospital:</b> {cd.get('hospital_name', 'N/A')}<br>
                          <b>Diagnosis:</b> {cd.get('diagnosis', 'N/A')}<br>
                          <b>Admission:</b> {cd.get('admission_date', 'N/A')}<br>
                          <b>Discharge:</b> {cd.get('discharge_date', 'N/A')}<br>
                          <b>Total Bill:</b> ₹{float(cd.get('total_bill_amount', 0)):,.2f}
                        </div>
                        """, unsafe_allow_html=True)
                    with d2:
                        st.markdown(f"""
                        <div class="info-card">
                          <strong style="color:#c0392b;">👨‍💼 Processing Details</strong><br><br>
                          <b>Agent:</b> {agent.get('name', 'N/A')}<br>
                          <b>Agent ID:</b> {agent.get('id', 'N/A')}<br>
                          <b>Risk Level:</b> {claim.get('risk_level', 'LOW')}<br>
                          <b>Bill Uploaded:</b> {'✅ Yes' if claim.get('bill_uploaded') else '❌ No'}<br>
                          <b>Last Updated:</b> {claim.get('last_updated', '')[:10]}
                        </div>
                        """, unsafe_allow_html=True)

                    # Deductions breakdown
                    if payout.get("deduction_breakdown"):
                        with st.expander("💰 Payout Calculation Breakdown"):
                            st.markdown(f"**Total Bill:** ₹{payout.get('total_bill', 0):,.2f}")
                            for item in payout.get("deduction_breakdown", []):
                                st.markdown(f"  ↳ {item}")
                            st.markdown(f"**Total Deductions:** ₹{payout.get('total_deductions', 0):,.2f}")
                            st.markdown(f"### ✅ Estimated Payout: ₹{payout.get('estimated_payout', 0):,.2f}")
                else:
                    st.error(f"❌ No claim found with Application No: **{track_input}**")

            elif or_emp.strip():
                with st.spinner("Fetching claims for employee..."):
                    try:
                        r = requests.get(f"{API}/claim/employee/{or_emp.strip()}", timeout=30)
                        if r.status_code == 200:
                            data = r.json()
                            claims_list = data.get("claims", [])
                            if claims_list:
                                st.success(f"Found **{len(claims_list)}** claim(s) for {or_emp.upper()}")
                                for c in claims_list:
                                    with st.expander(f"📋 {c.get('application_no')} — {c.get('status')}"):
                                        st.json(c)
                            else:
                                st.info("No claims found for this Employee ID.")
                    except Exception:
                        st.warning("Could not connect to backend.")
            else:
                st.warning("Please enter an Application Number or Employee ID.")


# ─── TAB: CLAIMS HISTORY ──────────────────────────────────────────────────────
elif st.session_state.active_tab == "history":
    st.markdown('<div class="section-title">📁 Claims History</div>', unsafe_allow_html=True)

    emp_id_input = st.text_input("Enter your Employee ID to view all claims", placeholder="e.g. LTM001")

    if emp_id_input.strip():
        try:
            r = requests.get(f"{API}/claim/employee/{emp_id_input.strip().upper()}", timeout=30)
            if r.status_code == 200:
                data = r.json()
                claims = data.get("claims", [])
                if claims:
                    st.success(f"Found **{len(claims)}** claim(s) for **{emp_id_input.upper()}**")
                    for claim in sorted(claims, key=lambda x: x.get("submitted_at", ""), reverse=True):
                        status = claim.get("status", "UNDER_REVIEW")
                        status_emoji = {"UNDER_REVIEW": "⏳", "APPROVED": "✅", "REJECTED": "❌",
                                        "DOCS_PENDING": "📄", "PAYMENT_PROCESSED": "💸"}.get(status, "📋")
                        with st.expander(f"{status_emoji} {claim.get('application_no')} — {status} — ₹{float(claim.get('estimated_payout', 0)):,.0f}"):
                            cd = claim.get("claim_details", {})
                            c1, c2, c3 = st.columns(3)
                            with c1:
                                st.metric("Total Bill", f"₹{float(cd.get('total_bill_amount', 0)):,.0f}")
                            with c2:
                                st.metric("Est. Payout", f"₹{float(claim.get('estimated_payout', 0)):,.0f}")
                            with c3:
                                st.metric("Risk Level", claim.get("risk_level", "LOW"))
                            st.markdown(f"**Hospital:** {cd.get('hospital_name', 'N/A')} | **Diagnosis:** {cd.get('diagnosis', 'N/A')}")
                            st.markdown(f"**Submitted:** {claim.get('submitted_at', '')[:10]} | **Agent:** {claim.get('assigned_agent', {}).get('name', 'N/A')}")
                else:
                    st.info("No claims found for this Employee ID.")
            else:
                st.error("Employee not found.")
        except Exception:
            st.warning("Could not connect to backend. Make sure FastAPI is running.")


# ─── TAB: FAQ ─────────────────────────────────────────────────────────────────
elif st.session_state.active_tab == "faq":
    st.markdown('<div class="section-title">❓ Policy FAQ & Help</div>', unsafe_allow_html=True)

    col_faq, col_ask = st.columns([2, 1])
    with col_faq:
        faqs = [
            ("How do I identify my insurance company?",
             "Your policy number prefix tells you: **N-** = NivaBupa, **S-** = Star Health, **C-** = CGTLI."),
            ("What documents do I need for a claim?",
             "You need: Discharge summary, itemized hospital bill, prescriptions, diagnostic reports, and a cancelled cheque."),
            ("How long do I have to file a claim?",
             "NivaBupa & Star Health: **15 days** from discharge. CGTLI: **20 days** from discharge."),
            ("What is a waiting period?",
             "A waiting period is the time before certain conditions are covered. Initial waiting: 30 days (except accidents). Pre-existing: 2–4 years depending on insurer."),
            ("Can I claim for my family?",
             "Yes, if they are registered as dependents on your policy. Check your policy card for listed dependents."),
            ("What if the hospital is not in the network?",
             "You can still be treated but must use the reimbursement method. Star Health applies 20% co-payment for non-network hospitals."),
            ("How to add a dependent to my policy?",
             f"Contact HR within 30 days of the life event at **hr-insurance@ltm.com** or **080-4001-5000 Ext 2034**."),
        ]
        for q, a in faqs:
            with st.expander(f"❓ {q}"):
                st.markdown(a)

    with col_ask:
        st.markdown("""
        <div class="info-card">
          <div style="font-weight:700;color:#c0392b;margin-bottom:10px;">🤖 Ask the AI</div>
          <div style="font-size:0.82rem;color:#666;">Have a policy question? Ask the AI assistant.</div>
        </div>
        """, unsafe_allow_html=True)
        faq_q = st.text_area("Your question", placeholder="e.g. Is my cataract surgery covered?", height=100)
        if st.button("Ask Assistant", use_container_width=True):
            if faq_q.strip():
                with st.spinner("Searching policy documents..."):
                    result = send_message(faq_q)
                st.markdown(f"""
                <div class="chat-bot">{result.get('response', '').replace(chr(10), '<br>')}</div>
                """, unsafe_allow_html=True)
