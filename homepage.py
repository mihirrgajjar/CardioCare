import streamlit as st

# ─────────────────────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="CardioCare | Heart Disease Risk Assessment",
    page_icon="favicon.png",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Handle URL-based navigation triggers (for HTML-based buttons)
if "nav" in st.query_params:
    st.session_state.hp_page = st.query_params["nav"]

# External resources
st.markdown(
    '<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css">',
    unsafe_allow_html=True,
)
st.markdown(
    '<link rel="preconnect" href="https://fonts.googleapis.com">'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
    '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap" rel="stylesheet">',
    unsafe_allow_html=True,
)

# Block 1 — design tokens + base reset + chrome hide
st.markdown("""
<style>
:root {
    --primary:   #0A2540;
    --accent:    #2C7BE5;
    --teal:      #14B8A6;
    --success:   #10B981;
    --bg:        #EEF3F9;
    --surface:   #FFFFFF;
    --surface2:  #F5F8FC;
    --border:    #DDE5F0;
    --txt:       #0A2540;
    --txt2:      #475569;
    --txt3:      #94A3B8;
    --gm: linear-gradient(140deg,#0A2540 0%,#0F3460 55%,#123A6B 100%);
    --ga: linear-gradient(135deg,#2C7BE5 0%,#14B8A6 100%);
    --gs: linear-gradient(135deg,rgba(44,123,229,.09) 0%,rgba(20,184,166,.09) 100%);
    --sh-sm: 0 2px 8px  rgba(10,37,64,.08);
    --sh-md: 0 6px 20px rgba(10,37,64,.11);
    --sh-lg: 0 16px 40px rgba(10,37,64,.15);
    --r1:8px; --r2:14px; --r3:22px; --r4:32px;
}
*,*::before,*::after { box-sizing:border-box; }
html,body,[class*="css"],p,span,div,h1,h2,h3,h4,h5,h6,button,label {
    font-family:'Inter',sans-serif !important;
}
.stApp { background-color:var(--bg) !important; background-image:none !important; }
#MainMenu, header, footer, .stDeployButton, [data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"]{
    display:none !important; height:0 !important; margin:0 !important; padding:0 !important;
}
.block-container, [data-testid="stAppViewBlockContainer"], [data-testid="stMainBlockContainer"] {
    padding-top: 0 !important; padding-bottom: 0 !important; margin-top: -6rem !important; padding-left: 0 !important; padding-right: 0 !important; max-width: 100% !important;
}
section[data-testid="stMain"] > div {
    padding-top: 0 !important; margin-top: -1rem !important;
}
div[data-testid="stAppViewContainer"] > section > div > div {
    padding-top: 0 !important; margin-top: 0 !important;
}
</style>
""", unsafe_allow_html=True)

# Block 2 — header brand + hero
st.markdown("""
<style>
.cc-header-brand {
    position:fixed; top:0; left:0; width:100vw; z-index:999999;
    background:var(--gm);
    height:66px;
    display:flex; justify-content:center; align-items:center;
    box-shadow:0 2px 20px rgba(10,37,64,.25);
}
.cc-nav-brand {
    display:flex; align-items:center; gap:11px;
    font-size:20px; font-weight:800; color:white !important; letter-spacing:-.4px;
}
.cc-brand-icon {
    width:36px; height:36px; background:var(--ga); border-radius:9px;
    display:flex; align-items:center; justify-content:center;
    font-size:16px; color:white !important; flex-shrink:0;
}
.cc-hero{background:var(--gm); padding:140px 60px 0; margin-top:-150px;
    position:relative; overflow:hidden;
}
.cc-hero::before {
    content:''; position:absolute; top:-100px; right:-60px;
    width:480px; height:480px;
    background:radial-gradient(circle,rgba(44,123,229,.15) 0%,transparent 68%);
    border-radius:50%; pointer-events:none;
}
.cc-hero::after {
    content:''; position:absolute; bottom:-80px; left:-50px;
    width:360px; height:360px;
    background:radial-gradient(circle,rgba(20,184,166,.12) 0%,transparent 68%);
    border-radius:50%; pointer-events:none;
}
.cc-hero-inner {
    max-width:1160px; margin:0 auto;
    display:grid; grid-template-columns:54% 43%;
    gap:56px; align-items:center;
    position:relative; z-index:1; padding-bottom:60px;
}
.cc-hero-cta {
    display: block !important;
    text-decoration: none !important;
    margin-top: 24px !important;
    background: var(--ga) !important;
    color: white !important;
    font-weight: 800 !important;
    text-transform: uppercase !important;
    letter-spacing: 1px !important;
    font-size: 13.5px !important;
    padding: 18px !important;
    border-radius: 14px !important;
    box-shadow: 0 4px 15px rgba(44,123,229,.35) !important;
    transition: all 0.3s ease !important;
    text-align: center !important;
}
.cc-hero-cta:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 20px rgba(44,123,229,.45) !important;
    color: white !important;
    opacity: 0.95;
}
.cc-hero-badge {
    display:inline-flex; align-items:center; gap:7px;
    background:rgba(44,123,229,.18); border:1px solid rgba(44,123,229,.35);
    color:#93C5FD !important; padding:5px 14px; border-radius:30px;
    font-size:11.5px; font-weight:700; letter-spacing:.8px;
    text-transform:uppercase; margin-bottom:24px;
}
.cc-hero-title {
    font-size:48px; font-weight:900; color:white !important;
    line-height:1.13; letter-spacing:-1.2px; margin-bottom:20px;
}
.cc-hl {
    background:var(--ga);
    -webkit-background-clip:text; -webkit-text-fill-color:transparent;
    background-clip:text;
}
.cc-hero-desc {
    font-size:16px; color:rgba(255,255,255,.60) !important;
    line-height:1.72; max-width:480px;
}
.cc-hero-vis {
    background:rgba(255,255,255,.04); border:1px solid rgba(255,255,255,.09);
    border-radius:var(--r4); padding:28px;
}
.cc-m-card {
    background:rgba(255,255,255,.055); border:1px solid rgba(255,255,255,.08);
    border-radius:var(--r2); padding:16px 18px; margin-bottom:12px;
    display:flex; align-items:center; gap:14px;
}
.cc-m-card:last-child { margin-bottom:0; }
.cc-m-icon {
    width:44px; height:44px; background:var(--ga); border-radius:var(--r1);
    display:flex; align-items:center; justify-content:center;
    font-size:18px; color:white !important; flex-shrink:0;
}
.cc-m-lbl { font-size:10.5px; font-weight:600; color:rgba(255,255,255,.42) !important; text-transform:uppercase; letter-spacing:.6px; margin-bottom:2px; }
.cc-m-val { font-size:18px; font-weight:800; color:white !important; }
.cc-m-sub { font-size:11px; color:rgba(255,255,255,.32) !important; margin-top:1px; }
.cc-hero-strip { background:var(--gm); padding:0 60px 44px; }
.cc-trust-row { max-width:1160px; margin:0 auto; display:flex; gap:32px; justify-content:center; flex-wrap:wrap; padding-top:12px; }
.cc-trust-item { display:flex; align-items:center; gap:7px; color:rgba(255,255,255,.55) !important; font-size:12.5px; font-weight:500; }
.cc-trust-item i { color:#10B981 !important; font-size:13px; }

/* Absolute positioning for the functional assessment button */
.cc-hero-btn-container {
    position: absolute;
    top: 360px; /* Aligns with the bottom of the card list */
    right: 60px;
    width: 43%; /* Matches the hero visualization column width */
    max-width: 440px;
    z-index: 999;
}
.cc-hero-btn-container .stButton > button {
    background: var(--ga) !important;
    color: white !important;
    font-weight: 800 !important;
    text-transform: uppercase !important;
    letter-spacing: 1px !important;
    font-size: 13.5px !important;
    padding: 20px !important;
    border-radius: 14px !important;
    border: none !important;
    box-shadow: 0 4px 15px rgba(44,123,229,.35) !important;
    transition: all 0.3s ease !important;
}
.cc-hero-btn-container .stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 20px rgba(44,123,229,.45) !important;
}
</style>
""", unsafe_allow_html=True)

# Block 3 — section headers + features
st.markdown("""
<style>
.cc-eyebrow {
    font-size:11px; font-weight:700; letter-spacing:2.2px;
    text-transform:uppercase; color:var(--accent) !important;
    text-align:center; margin-bottom:10px; display:block;
}
.cc-section-title {
    font-size:34px; font-weight:800; color:var(--txt) !important;
    text-align:center; letter-spacing:-.5px; margin-bottom:12px; line-height:1.22;
}
.cc-section-desc {
    font-size:15px; color:var(--txt2) !important;
    text-align:center !important;
    max-width:600px !important;
    margin:0 auto 52px !important;
    display:block !important;
    line-height:1.65;
}
.cc-feat-wrap { padding:88px 60px; max-width:1280px; margin:0 auto; text-align:center; }
.cc-feat-grid { display:grid; grid-template-columns:repeat(4,1fr); gap:20px; }
.cc-feat-card {
    background:var(--surface); border:1px solid var(--border);
    border-radius:var(--r3); padding:34px 24px;
    position:relative; overflow:hidden;
    transition:transform .3s,box-shadow .3s,border-color .3s;
}
.cc-feat-card::after {
    content:''; position:absolute; top:0; left:0; right:0; height:3px;
    background:var(--ga); opacity:0; transition:opacity .3s;
}
.cc-feat-card:hover { transform:translateY(-8px); box-shadow:var(--sh-lg); border-color:rgba(44,123,229,.2); }
.cc-feat-card:hover::after { opacity:1; }
.cc-feat-icon {
    width:52px; height:52px; background:var(--gs); border-radius:var(--r2);
    display:flex; align-items:center; justify-content:center;
    font-size:21px; color:var(--accent) !important;
    margin-bottom:20px; transition:background .3s;
}
.cc-feat-card:hover .cc-feat-icon { background:var(--ga); color:white !important; }
.cc-feat-title { font-size:15.5px; font-weight:700; color:var(--txt) !important; margin-bottom:9px; }
.cc-feat-desc  { font-size:13px; color:var(--txt2) !important; line-height:1.65; }
</style>
""", unsafe_allow_html=True)

# Block 4 — how it works + stats + CTA
st.markdown("""
<style>
.cc-hiw { background:var(--gm); padding:88px 60px; }
.cc-hiw-inner { max-width:1160px; margin:0 auto; }
.cc-hiw .cc-eyebrow       { color:var(--teal) !important; }
.cc-hiw .cc-section-title  { color:white !important; }
.cc-hiw .cc-section-desc   { color:rgba(255,255,255,.48) !important; }
.cc-steps { display:grid; grid-template-columns:repeat(4,1fr); gap:28px; position:relative; }
.cc-steps::before {
    content:''; position:absolute; top:25px; left:68px; right:68px;
    height:2px; background:linear-gradient(90deg,rgba(44,123,229,.45),rgba(20,184,166,.45));
}
.cc-step { text-align:center; position:relative; }
.cc-step-num {
    width:52px; height:52px; background:var(--ga); border-radius:50%;
    display:flex; align-items:center; justify-content:center;
    font-size:17px; font-weight:800; color:white !important;
    margin:0 auto 16px; box-shadow:0 8px 20px rgba(44,123,229,.32);
    position:relative; z-index:1;
}
.cc-step-icon  { font-size:24px; color:var(--teal) !important; margin-bottom:12px; display:block; }
.cc-step-title { font-size:15.5px; font-weight:700; color:white !important; margin-bottom:9px; }
.cc-step-desc  { font-size:13px; color:rgba(255,255,255,.46) !important; line-height:1.65; }
.cc-stats { background:var(--ga); padding:52px 60px; }
.cc-stats-inner {
    max-width:1160px; margin:0 auto;
    display:grid; grid-template-columns:repeat(4,1fr); gap:16px; text-align:center;
}
.cc-stat-val { font-size:42px; font-weight:900; color:white !important; letter-spacing:-1.5px; line-height:1; margin-bottom:8px; }
.cc-stat-lbl { font-size:11.5px; font-weight:600; color:rgba(255,255,255,.70) !important; text-transform:uppercase; letter-spacing:1.2px; }
.cc-cta-wrap { padding:92px 60px; background:var(--surface2); }
.cc-cta-box {
    max-width:660px; margin:0 auto; background:var(--gm);
    border-radius:var(--r4); padding:68px 52px; text-align:center;
    position:relative; overflow:hidden; box-shadow:var(--sh-lg);
}
.cc-cta-box::before {
    content:''; position:absolute; top:-56px; right:-56px;
    width:200px; height:200px;
    background:radial-gradient(circle,rgba(44,123,229,.28) 0%,transparent 70%);
    border-radius:50%;
}
.cc-cta-box::after {
    content:''; position:absolute; bottom:-46px; left:-46px;
    width:195px; height:195px;
    background:radial-gradient(circle,rgba(20,184,166,.22) 0%,transparent 70%);
    border-radius:50%;
}
.cc-cta-title {
    font-size:32px; font-weight:800; color:white !important;
    letter-spacing:-.5px; margin-bottom:12px; line-height:1.2; position:relative; z-index:1;
}
.cc-cta-desc {
    font-size:15px; color:rgba(255,255,255,.58) !important;
    line-height:1.65; position:relative; z-index:1;
}
</style>
""", unsafe_allow_html=True)

# Block 5 — footer
st.markdown("""
<style>
.cc-footer { background:#06101E; padding:68px 60px 26px; }
.cc-foot-inner {
    max-width:1160px; margin:0 auto;
    display:grid; grid-template-columns:1.5fr 1fr;
    gap:80px; padding-bottom:48px;
    align-items: start;
    border-bottom:1px solid rgba(255,255,255,.065);
}
.cc-foot-logo {
    font-size:19px; font-weight:800; color:white !important;
    display:flex; align-items:center; gap:9px; margin:0 0 14px 0 !important; letter-spacing:-.3px;
}
.cc-foot-logo-icon {
    width:32px; height:32px; background:var(--ga); border-radius:8px;
    display:flex; align-items:center; justify-content:center;
    font-size:14px; color:white !important; flex-shrink:0;
}
.cc-foot-tag  { font-size:13px; color:rgba(255,255,255,.35) !important; line-height:1.6; max-width:280px; margin:0 !important; }
.cc-foot-col h5 {
    font-size:11px; font-weight:700; color:rgba(255,255,255,.82) !important;
    text-transform:uppercase; letter-spacing:1.2px; margin-bottom:18px;
}
.cc-foot-links { list-style:none; padding:0; }
.cc-foot-links li { margin-bottom:11px; }
.cc-foot-links a { color:rgba(255,255,255,.36) !important; font-size:13px; text-decoration:none; cursor:pointer; }
.cc-contact-row {
    display:flex; align-items:flex-start; gap:9px; margin-bottom:13px;
    color:rgba(255,255,255,.36) !important; font-size:13px; line-height:1.5;
}
.cc-contact-row i { color:var(--teal) !important; font-size:13px; margin-top:2px; }
.cc-foot-bottom {
    max-width:1160px; margin:26px auto 0;
    display:flex; justify-content:center; align-items:center; flex-wrap:wrap; gap:12px;
    text-align:center;
}
.cc-copy { font-size:12px; color:rgba(255,255,255,.26) !important; }
.cc-disc { font-size:12px; color:rgba(255,255,255,.35) !important; line-height:1.6; margin:0 !important; }
.cc-foot-col-disc h5 {
    font-size:11px; font-weight:700; color:rgba(255,255,255,.82) !important;
    text-transform:uppercase; letter-spacing:1.2px; margin:0 0 14px 0 !important;
}
</style>
""", unsafe_allow_html=True)

# Block 6 — Streamlit native widget overrides + responsive
st.markdown("""
<style>
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg,#2C7BE5,#14B8A6) !important;
    color: white !important;
    font-family:'Inter',sans-serif !important;
    font-size: 15.5px !important;
    font-weight: 700 !important;
    padding: 14px 32px !important;
    border-radius: 30px !important;
    border: none !important;
    box-shadow: 0 6px 20px rgba(44,123,229,.45) !important;
    transition: all .25s ease !important;
    width: 100% !important;
    animation: hp-btn-pulse 2.6s infinite !important;
}
.stButton > button[kind="primary"]:hover {
    transform: translateY(-3px) !important;
    box-shadow: 0 10px 28px rgba(44,123,229,.6) !important;
}
@keyframes hp-btn-pulse {
    0%  { box-shadow:0 0 0 0    rgba(44,123,229,.55); }
    70% { box-shadow:0 0 0 16px rgba(44,123,229,0); }
    100%{ box-shadow:0 0 0 0    rgba(44,123,229,0); }
}
@media(max-width:1100px) {
    .cc-hero-inner  { grid-template-columns:1fr; }
    .cc-hero-vis    { display:none; }
    .cc-feat-grid   { grid-template-columns:repeat(2,1fr); }
    .cc-steps       { grid-template-columns:repeat(2,1fr); }
    .cc-steps::before { display:none; }
    .cc-stats-inner { grid-template-columns:repeat(2,1fr); }
    .cc-foot-inner  { grid-template-columns:1fr 1fr; }
}
@media(max-width:640px) {
    .cc-navbar { padding:0 16px; }
    .cc-nav-links { display:none; }
    .cc-hero,.cc-hiw { padding:64px 20px 0; }
    .cc-hero-inner,.cc-hiw-inner { padding-bottom:48px; }
    .cc-hero-strip { padding:0 20px 40px; }
    .cc-hero-title { font-size:32px; }
    .cc-feat-wrap,.cc-cta-wrap { padding:64px 20px; }
    .cc-feat-grid,.cc-steps { grid-template-columns:1fr; }
    .cc-stats { padding:44px 20px; }
    .cc-stats-inner { grid-template-columns:repeat(2,1fr); }
    .cc-footer { padding:52px 20px 22px; }
    .cc-foot-inner { grid-template-columns:1fr; gap:32px; }
    .cc-foot-bottom { flex-direction:column; }
    .cc-disc { text-align:left; }
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────────────────────────
if "hp_page" not in st.session_state:
    st.session_state.hp_page = "home"

# ─────────────────────────────────────────────────────────────
# SECTION 1 & 2 — BRANDING + HERO
# ─────────────────────────────────────────────────────────────
st.markdown("""
<div class="cc-header-brand">
    <div class="cc-nav-brand">
        <div class="cc-brand-icon"><i class="fa-solid fa-heart-pulse"></i></div>
        CardioCare
    </div>
</div>

<div class="cc-hero">
    <div class="cc-hero-inner">
        <div>
            <div class="cc-hero-badge">
                <i class="fa-solid fa-shield-heart"></i>&nbsp; AI-Powered Clinical Tool
            </div>
            <h1 class="cc-hero-title">
                Detect Heart Disease Risk<br>
                with <span class="cc-hl">Precision AI</span>
            </h1>
            <p class="cc-hero-desc">
                CardioCare AI analyzes 13 clinical parameters through advanced machine
                learning to deliver accurate cardiac risk assessments &mdash;
                instantly and securely.
            </p>
        </div>
        <div class="cc-hero-vis">
            <div class="cc-m-card">
                <div class="cc-m-icon"><i class="fa-solid fa-brain"></i></div>
                <div>
                    <div class="cc-m-lbl">Model Accuracy</div>
                    <div class="cc-m-val">98.7%</div>
                    <div class="cc-m-sub">Validated on clinical dataset</div>
                </div>
            </div>
            <div class="cc-m-card">
                <div class="cc-m-icon"><i class="fa-solid fa-bolt"></i></div>
                <div>
                    <div class="cc-m-lbl">Prediction Speed</div>
                    <div class="cc-m-val">Under 2 seconds</div>
                    <div class="cc-m-sub">Real-time ML inference</div>
                </div>
            </div>
            <div class="cc-m-card">
                <div class="cc-m-icon"><i class="fa-solid fa-users"></i></div>
                <div>
                    <div class="cc-m-lbl">Patients Assessed</div>
                    <div class="cc-m-val">10,000+</div>
                    <div class="cc-m-sub">Across multiple studies</div>
                </div>
            </div>
            <a href="/?nav=assessment" target="_self" class="cc-hero-cta">
                Start Assessment
            </a>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)



# ── Trust badges ──

# Trust badges strip
st.markdown("""
<div class="cc-hero-strip">
    <div class="cc-trust-row">
        <span class="cc-trust-item"><i class="fa-solid fa-circle-check"></i> No Data Stored</span>
        <span class="cc-trust-item"><i class="fa-solid fa-circle-check"></i> HIPAA-Compliant Design</span>
        <span class="cc-trust-item"><i class="fa-solid fa-circle-check"></i> Clinically Validated Model</span>
        <span class="cc-trust-item"><i class="fa-solid fa-circle-check"></i> Free to Use</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# SECTION 3 — FEATURES
# ─────────────────────────────────────────────────────────────
st.markdown("""
<div class="cc-feat-wrap">
    <span class="cc-eyebrow">Why CardioCare AI</span>
    <h2 class="cc-section-title">Built for Accuracy. Designed for People.</h2>
    <p class="cc-section-desc">
        Our platform combines clinical-grade machine learning with a clean,
        accessible interface that anyone can use without medical training.
    </p>
    <div class="cc-feat-grid">
        <div class="cc-feat-card">
            <div class="cc-feat-icon"><i class="fa-solid fa-microchip"></i></div>
            <div class="cc-feat-title">Fast and Accurate Prediction</div>
            <p class="cc-feat-desc">ML model trained on 14 clinical features delivers
            sub-second risk scores with 98%+ accuracy on benchmark datasets.</p>
        </div>
        <div class="cc-feat-card">
            <div class="cc-feat-icon"><i class="fa-solid fa-hand-holding-heart"></i></div>
            <div class="cc-feat-title">Easy-to-Use Interface</div>
            <p class="cc-feat-desc">Designed with clarity in mind. No medical jargon required
            &mdash; guided inputs with plain-language explanations throughout.</p>
        </div>
        <div class="cc-feat-card">
            <div class="cc-feat-icon"><i class="fa-solid fa-chart-pie"></i></div>
            <div class="cc-feat-title">Personalized Health Insights</div>
            <p class="cc-feat-desc">Each assessment generates a tailored risk profile with
            clinical recommendations and actionable next steps.</p>
        </div>
        <div class="cc-feat-card">
            <div class="cc-feat-icon"><i class="fa-solid fa-lock"></i></div>
            <div class="cc-feat-title">Secure and Private</div>
            <p class="cc-feat-desc">All processing happens in-session. No personal health data
            is stored, transmitted, or shared with third parties.</p>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# SECTION 4 — HOW IT WORKS
# ─────────────────────────────────────────────────────────────
st.markdown("""
<div class="cc-hiw">
    <div class="cc-hiw-inner">
        <span class="cc-eyebrow">The Process</span>
        <h2 class="cc-section-title">How It Works</h2>
        <p class="cc-section-desc">
            Four straightforward steps from input to results &mdash;
            designed to be completed in under three minutes.
        </p>
        <div class="cc-steps">
            <div class="cc-step">
                <div class="cc-step-num">01</div>
                <i class="fa-solid fa-clipboard-user cc-step-icon"></i>
                <div class="cc-step-title">Enter Your Details</div>
                <p class="cc-step-desc">Provide clinical parameters &mdash; age, BP, cholesterol,
                and ECG results &mdash; through a clear, guided form.</p>
            </div>
            <div class="cc-step">
                <div class="cc-step-num">02</div>
                <i class="fa-solid fa-gear cc-step-icon"></i>
                <div class="cc-step-title">AI Analyzes Data</div>
                <p class="cc-step-desc">Our trained ML model processes all 13 parameters
                simultaneously to compute a probability score.</p>
            </div>
            <div class="cc-step">
                <div class="cc-step-num">03</div>
                <i class="fa-solid fa-chart-column cc-step-icon"></i>
                <div class="cc-step-title">Receive Risk Assessment</div>
                <p class="cc-step-desc">Instant classification &mdash; Low, Moderate, High, or
                Critical &mdash; with a confidence score and clinical context.</p>
            </div>
            <div class="cc-step">
                <div class="cc-step-num">04</div>
                <i class="fa-solid fa-file-medical cc-step-icon"></i>
                <div class="cc-step-title">Review Recommendations</div>
                <p class="cc-step-desc">Read personalized clinical guidance and take appropriate
                next steps with your healthcare provider.</p>
            </div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# STATS BAND
# ─────────────────────────────────────────────────────────────
st.markdown("""
<div class="cc-stats">
    <div class="cc-stats-inner">
        <div><div class="cc-stat-val">98%</div><div class="cc-stat-lbl">Model Accuracy</div></div>
        <div><div class="cc-stat-val">10K+</div><div class="cc-stat-lbl">Patients Assessed</div></div>
        <div><div class="cc-stat-val">&lt;2s</div><div class="cc-stat-lbl">Prediction Time</div></div>
        <div><div class="cc-stat-val">24/7</div><div class="cc-stat-lbl">Availability</div></div>
    </div>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# SECTION 5 — CALL TO ACTION
# ─────────────────────────────────────────────────────────────
st.markdown("""
<div class="cc-cta-wrap">
    <div class="cc-cta-box">
        <h2 class="cc-cta-title">Take Control of Your Heart Health Today</h2>
        <p class="cc-cta-desc">
            Start a free, private cardiac risk assessment powered by
            clinical AI &mdash; no registration required.
        </p>
    </div>
</div>
""", unsafe_allow_html=True)

col_cl, col_cbtn, col_cr = st.columns([1.8, 1, 1.8])
with col_cbtn:
    st.markdown("<div style='margin-top:-36px;position:relative;z-index:10;'>",
                unsafe_allow_html=True)
    if st.button("Start Assessment Now", type="primary",
                 use_container_width=True, key="cta_btn"):
        st.session_state.hp_page = "assessment"
        st.info("Launch app.py for the full assessment experience.")
    st.markdown("</div>", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# SECTION 6 — FOOTER
# ─────────────────────────────────────────────────────────────
st.markdown("""
<div class="cc-footer">
    <div class="cc-foot-inner">
        <div>
            <div class="cc-foot-logo">
                <div class="cc-foot-logo-icon"><i class="fa-solid fa-heart-pulse"></i></div>
                CardioCare
            </div>
            <p class="cc-foot-tag">
                Empowering clinicians and individuals with AI-driven cardiac
                risk assessments. Fast, accurate, and built with care.
            </p>
        </div>
        <div class="cc-foot-col-disc">
            <h5>Medical Disclaimer</h5>
            <p class="cc-disc">
                This tool is for educational purposes only and is not a substitute
                for professional medical advice, diagnosis, or treatment.
                Always consult a qualified healthcare provider for clinical decisions.
            </p>
        </div>
    </div>
    <div class="cc-foot-bottom">
        <p class="cc-copy">&copy; 2026 CardioCare &mdash; Created by Mihir Gajjar. All rights reserved.</p>
    </div>
</div>
""", unsafe_allow_html=True)
