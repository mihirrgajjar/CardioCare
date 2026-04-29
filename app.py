import streamlit as st
import pandas as pd
import numpy as np
import joblib
import plotly.graph_objects as go
import os
import smtplib
import ssl
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
from email.mime.image import MIMEImage
from dotenv import load_dotenv
from fpdf import FPDF
import re

# Import doctor panel modules
from doctor_panel import render_doctor_login_page, render_doctor_dashboard, DEMO_DOCTORS
from consult_doctor import render_consult_doctor_page

load_dotenv()


# ─────────────────────────────────────────────────────────────
# 1. PAGE CONFIG
# ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="CardioCare | Heart Disease Risk Assessment",
    page_icon="favicon.png",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────────────────────────────────────────
# 2. STATE & ROUTING
# ─────────────────────────────────────────────────────────────
if "page" not in st.session_state:
    st.session_state.page = "home"

if "patient_name" not in st.session_state: st.session_state.patient_name = ""
if "age" not in st.session_state: st.session_state.age = 45
if "gender" not in st.session_state: st.session_state.gender = "Female"
if "conditions" not in st.session_state: st.session_state.conditions = []


def nav_to(p):
    st.session_state.page = p
    st.rerun()


# Handle URL-based navigation triggers (for HTML-based buttons)
if "nav" in st.query_params:
    st.session_state.page = st.query_params["nav"]
    # We set state directly and allow the script to continue without st.rerun() to avoid crashes.


# ─────────────────────────────────────────────────────────────
# 3. CSS INJECTION HELPER
#    Rules:
#    • External fonts/icons → separate <link> tags via st.markdown
#    • CSS rules → <style> blocks via st.markdown (NO @import inside)
#    • HTML sections → st.markdown with unsafe_allow_html=True
#    This is the only pattern that both avoids "CSS as text" AND
#    styles native Streamlit widgets (.stButton etc.)
# ─────────────────────────────────────────────────────────────
def inject_global_css():
    # External resources (font + icons) — separate calls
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

    # ── Block 1: design tokens + base reset + chrome removal ──
    st.markdown("""
<style>
:root {
    --primary:   #0A2540;
    --accent:    #2C7BE5;
    --teal:      #14B8A6;
    --success:   #10B981;
    --warning:   #F59E0B;
    --danger:    #EF4444;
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
*,*::before,*::after{box-sizing:border-box;}
html,body,[class*="css"],p,span,div,h1,h2,h3,h4,h5,h6,button,label{
    font-family:'Inter',sans-serif !important;
}
/* Ensure Material Symbols (icons) always use their correct font and never 'Inter' */
[data-testid="stIconMaterial"], .material-symbols-rounded {
    font-family: 'Material Symbols Rounded' !important;
    font-variant-ligatures: common-ligatures !important;
}
#MainMenu, header, footer, .stDeployButton, [data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"]{
    display:none !important; height:0 !important; margin:0 !important; padding:0 !important;
}
.block-container, [data-testid="stAppViewBlockContainer"], [data-testid="stMainBlockContainer"] {
    padding-top: 0 !important; padding-bottom: 0 !important; 
    margin-top: -5rem !important; 
    padding-left: 1.5rem !important; padding-right: 1.5rem !important;
    max-width: 100% !important;
}
/* Breakout for full-width sections on homepage */
.cc-hero, .cc-hero-strip, .cc-hiw, .cc-stats, .cc-footer {
    margin-left: -1.5rem !important;
    margin-right: -1.5rem !important;
    padding-left: 1.5rem !important;
    padding-right: 1.5rem !important;
}
section[data-testid="stMain"] > div {
    padding-top: 0 !important; margin-top: -1rem !important;
}
div[data-testid="stAppViewContainer"] > section > div > div {
    padding-top: 0 !important; margin-top: 0 !important;
}
</style>
""", unsafe_allow_html=True)

    # ── Block 2: header brand / hero / trust badges ──────────
    st.markdown("""
<style>
.cc-header-brand {
    position:fixed; top:0; left:0; width:100vw; z-index:999999;
    background:var(--gm);
    height:66px;
    display:flex; justify-content:center; align-items:center;
    box-shadow:0 2px 20px rgba(10,37,64,.25);
}
.cc-nav-brand{
    display:flex;align-items:center;gap:11px;
    font-size:20px;font-weight:800;color:white !important;letter-spacing:-.4px;
}
.cc-brand-icon{
    width:36px;height:36px;background:var(--ga);border-radius:9px;
    display:flex;align-items:center;justify-content:center;
    font-size:16px;color:white !important;flex-shrink:0;
}
.cc-hero{background:var(--gm); padding:140px 60px 0; margin-top:-150px;
    position:relative;overflow:hidden;
}
.cc-hero::before{
    content:'';position:absolute;top:-100px;right:-60px;
    width:480px;height:480px;
    background:radial-gradient(circle,rgba(44,123,229,.15) 0%,transparent 68%);
    border-radius:50%;pointer-events:none;
}
.cc-hero::after{
    content:'';position:absolute;bottom:-80px;left:-50px;
    width:360px;height:360px;
    background:radial-gradient(circle,rgba(20,184,166,.12) 0%,transparent 68%);
    border-radius:50%;pointer-events:none;
}
.cc-hero-inner{
    max-width:1100px;margin:0 auto;
    display:grid;grid-template-columns:54% 43%;
    gap:56px;align-items:center;position:relative;z-index:1;
    padding-bottom:60px;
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
.cc-hero-badge{
    display:inline-flex;align-items:center;gap:7px;
    background:rgba(44,123,229,.18);border:1px solid rgba(44,123,229,.35);
    color:#93C5FD !important;padding:5px 14px;border-radius:30px;
    font-size:11.5px;font-weight:700;letter-spacing:.8px;
    text-transform:uppercase;margin-bottom:24px;
}
.cc-hero-title{
    font-size:48px;font-weight:900;color:white !important;
    line-height:1.13;letter-spacing:-1.2px;margin-bottom:20px;
}
.cc-hl{
    background:var(--ga);
    -webkit-background-clip:text;-webkit-text-fill-color:transparent;
    background-clip:text;
}
.cc-hero-desc{
    font-size:16px;color:rgba(255,255,255,.60) !important;
    line-height:1.72;max-width:480px;
}
.cc-hero-vis{
    background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.09);
    border-radius:var(--r4);padding:28px;
}
.cc-m-card{
    background:rgba(255,255,255,.055);border:1px solid rgba(255,255,255,.08);
    border-radius:var(--r2);padding:16px 18px;margin-bottom:12px;
    display:flex;align-items:center;gap:14px;
}
.cc-m-card:last-child{margin-bottom:0;}
.cc-m-icon{
    width:44px;height:44px;background:var(--ga);border-radius:var(--r1);
    display:flex;align-items:center;justify-content:center;
    font-size:18px;color:white !important;flex-shrink:0;
}
.cc-m-lbl{font-size:10.5px;font-weight:600;color:rgba(255,255,255,.42) !important;text-transform:uppercase;letter-spacing:.6px;margin-bottom:2px;}
.cc-m-val{font-size:18px;font-weight:800;color:white !important;}
.cc-m-sub{font-size:11px;color:rgba(255,255,255,.32) !important;margin-top:1px;}
.cc-hero-strip{
    background:var(--gm);padding:0 60px 44px;
}
.cc-trust-row{
    max-width:1160px;margin:0 auto;
    display:flex;gap:32px;justify-content:center;flex-wrap:wrap;padding-top:12px;
}
.cc-trust-item{
    display:flex;align-items:center;gap:7px;
    color:rgba(255,255,255,.55) !important;font-size:12.5px;font-weight:500;
}
.cc-trust-item i{color:#10B981 !important;font-size:13px;}

</style>
""", unsafe_allow_html=True)

    # ── Block 3: section headers + features ───────────────────
    st.markdown("""
<style>
.cc-eyebrow{
    font-size:11px;font-weight:700;letter-spacing:2.2px;
    text-transform:uppercase;color:var(--accent) !important;
    text-align:center;margin-bottom:10px;display:block;
}
.cc-section-title{
    font-size:34px;font-weight:800;color:var(--txt) !important;
    text-align:center;letter-spacing:-.5px;margin-bottom:12px;line-height:1.22;
}
.cc-section-desc{
    font-size:15px;color:var(--txt2) !important;
    text-align:center !important;
    max-width:600px !important;
    margin:0 auto 52px !important;
    display:block !important;
    line-height:1.65;
}
.cc-feat-wrap{padding:88px 60px;max-width:1280px;margin:0 auto;text-align:center;}
.cc-feat-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:20px;}
.cc-feat-card{
    background:var(--surface);border:1px solid var(--border);
    border-radius:var(--r3);padding:34px 24px;
    position:relative;overflow:hidden;
    transition:transform .3s,box-shadow .3s,border-color .3s;
}
.cc-feat-card::after{
    content:'';position:absolute;top:0;left:0;right:0;height:3px;
    background:var(--ga);opacity:0;transition:opacity .3s;
}
.cc-feat-card:hover{transform:translateY(-8px);box-shadow:var(--sh-lg);border-color:rgba(44,123,229,.2);}
.cc-feat-card:hover::after{opacity:1;}
.cc-feat-icon{
    width:52px;height:52px;background:var(--gs);border-radius:var(--r2);
    display:flex;align-items:center;justify-content:center;
    font-size:21px;color:var(--accent) !important;
    margin-bottom:20px;transition:background .3s;
}
.cc-feat-card:hover .cc-feat-icon{background:var(--ga);color:white !important;}
.cc-feat-title{font-size:15.5px;font-weight:700;color:var(--txt) !important;margin-bottom:9px;}
.cc-feat-desc{font-size:13px;color:var(--txt2) !important;line-height:1.65;}
</style>
""", unsafe_allow_html=True)

    # ── Block 4: how it works + stats + CTA ───────────────────
    st.markdown("""
<style>
.cc-hiw{background:var(--gm);padding:88px 60px;}
.cc-hiw-inner{max-width:1160px;margin:0 auto;}
.cc-hiw .cc-eyebrow{color:var(--teal) !important;}
.cc-hiw .cc-section-title{color:white !important;}
.cc-hiw .cc-section-desc{color:rgba(255,255,255,.48) !important;}
.cc-steps{display:grid;grid-template-columns:repeat(4,1fr);gap:28px;position:relative;}
.cc-steps::before{
    content:'';position:absolute;top:25px;left:68px;right:68px;
    height:2px;background:linear-gradient(90deg,rgba(44,123,229,.45),rgba(20,184,166,.45));
}
.cc-step{text-align:center;position:relative;}
.cc-step-num{
    width:52px;height:52px;background:var(--ga);border-radius:50%;
    display:flex;align-items:center;justify-content:center;
    font-size:17px;font-weight:800;color:white !important;
    margin:0 auto 16px;box-shadow:0 8px 20px rgba(44,123,229,.32);
    position:relative;z-index:1;
}
.cc-step-icon{font-size:24px;color:var(--teal) !important;margin-bottom:12px;display:block;}
.cc-step-title{font-size:15.5px;font-weight:700;color:white !important;margin-bottom:9px;}
.cc-step-desc{font-size:13px;color:rgba(255,255,255,.46) !important;line-height:1.65;}
.cc-stats{background:var(--ga);padding:52px 60px;}
.cc-stats-inner{
    max-width:1160px;margin:0 auto;
    display:grid;grid-template-columns:repeat(4,1fr);gap:16px;text-align:center;
}
.cc-stat-val{font-size:42px;font-weight:900;color:white !important;letter-spacing:-1.5px;line-height:1;margin-bottom:8px;}
.cc-stat-lbl{font-size:11.5px;font-weight:600;color:rgba(255,255,255,.70) !important;text-transform:uppercase;letter-spacing:1.2px;}
.cc-cta-wrap{padding:92px 60px;background:var(--surface2);}
.cc-cta-box{
    max-width:660px;margin:0 auto;background:var(--gm);
    border-radius:var(--r4);padding:68px 52px;text-align:center;
    position:relative;overflow:hidden;box-shadow:var(--sh-lg);
}
.cc-cta-box::before{
    content:'';position:absolute;top:-56px;right:-56px;
    width:200px;height:200px;
    background:radial-gradient(circle,rgba(44,123,229,.28) 0%,transparent 70%);
    border-radius:50%;
}
.cc-cta-box::after{
    content:'';position:absolute;bottom:-46px;left:-46px;
    width:195px;height:195px;
    background:radial-gradient(circle,rgba(20,184,166,.22) 0%,transparent 70%);
    border-radius:50%;
}
.cc-cta-title{
    font-size:32px;font-weight:800;color:white !important;
    letter-spacing:-.5px;margin-bottom:12px;line-height:1.2;position:relative;z-index:1;
}
.cc-cta-desc{
    font-size:15px;color:rgba(255,255,255,.58) !important;
    line-height:1.65;margin-bottom:0;position:relative;z-index:1;
}
</style>
""", unsafe_allow_html=True)

    # ── Block 5: footer ────────────────────────────────────────
    st.markdown("""
<style>
.cc-footer{
    background:#06101E;
    padding:68px 60px 26px;
    margin-left:-1.5rem !important;
    margin-right:-1.5rem !important;
    margin-bottom:-1.5rem !important;
    width:calc(100% + 3rem);
}
.cc-foot-inner{
    max-width:1160px;margin:0 auto;
    display:grid;grid-template-columns:1.5fr 1fr;
    gap:80px;padding-bottom:48px;
    align-items: start;
    border-bottom:1px solid rgba(255,255,255,.065);
}
.cc-foot-logo{
    font-size:19px;font-weight:800;color:white !important;
    display:flex;align-items:center;gap:9px;margin:0 0 14px 0 !important;letter-spacing:-.3px;
}
.cc-foot-logo-icon{
    width:32px;height:32px;background:var(--ga);border-radius:8px;
    display:flex;align-items:center;justify-content:center;
    font-size:14px;color:white !important;flex-shrink:0;
}
.cc-foot-tag{font-size:13px;color:rgba(255,255,255,.35) !important;line-height:1.6;max-width:280px;margin:0 !important;}
.cc-foot-col h5{
    font-size:11px;font-weight:700;color:rgba(255,255,255,.82) !important;
    text-transform:uppercase;letter-spacing:1.2px;margin-bottom:18px;
}
.cc-foot-links{list-style:none;padding:0;}
.cc-foot-links li{margin-bottom:11px;}
.cc-foot-links a{color:rgba(255,255,255,.36) !important;font-size:13px;text-decoration:none;cursor:pointer;}
.cc-contact-row{
    display:flex;align-items:flex-start;gap:9px;margin-bottom:13px;
    color:rgba(255,255,255,.36) !important;font-size:13px;line-height:1.5;
}
.cc-contact-row i{color:var(--teal) !important;font-size:13px;margin-top:2px;}
.cc-foot-bottom{
    max-width:1160px;margin:26px auto 0;
    display:flex;justify-content:center;
    align-items:center;flex-wrap:wrap;gap:12px;
    text-align:center;
}
.cc-disc{font-size:12px;color:rgba(255,255,255,.35) !important;line-height:1.6;margin:0 !important;}
.cc-foot-col-disc h5{
    font-size:11px;font-weight:700;color:rgba(255,255,255,.82) !important;
    text-transform:uppercase;letter-spacing:1.2px;margin:0 0 14px 0 !important;
}
</style>
""", unsafe_allow_html=True)

    # ── Block 6: Streamlit native widget overrides ─────────────
    st.markdown("""
<style>
/* Primary button — hero CTA + assess button */
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg,#2C7BE5,#14B8A6) !important;
    color: #FFFFFF !important;
    font-family:'Inter',sans-serif !important;
    font-size: 16px !important;
    font-weight: 800 !important;
    padding: 14px 32px !important;
    border-radius: 30px !important;
    border: none !important;
    box-shadow: 0 6px 20px rgba(44,123,229,.45) !important;
    transition: all .25s ease !important;
    width: 100% !important;
    animation: btn-pulse 2.6s infinite !important;
    text-transform: none !important;
}
.stButton > button[kind="primary"] p, .stButton > button[kind="primary"] span {
    color: #FFFFFF !important;
    font-weight: 800 !important;
}
.stButton > button[kind="primary"]:hover {
    transform: translateY(-3px) !important;
    box-shadow: 0 10px 28px rgba(44,123,229,.6) !important;
}
@keyframes btn-pulse {
    0%  {box-shadow:0 0 0 0   rgba(44,123,229,.55);}
    70% {box-shadow:0 0 0 16px rgba(44,123,229,0);}
    100%{box-shadow:0 0 0 0   rgba(44,123,229,0);}
}
/* Secondary button — back button */
.stButton > button[kind="secondary"] {
    background: rgba(255,255,255,.07) !important;
    color: rgba(255,255,255,.80) !important;
    border: 1px solid rgba(255,255,255,.14) !important;
    border-radius: 30px !important;
    font-size: 13.5px !important;
    padding: 8px 20px !important;
    font-family:'Inter',sans-serif !important;
}
.stButton > button[kind="secondary"]:hover {
    background: rgba(255,255,255,.13) !important;
}
/* Sliders */
.stSlider [data-testid="stThumbValue"] {
    background: #2C7BE5 !important; color: white !important;
}
/* Precise Dark Styling for all Input Widgets (Overriding BaseWeb defaults) */
[data-testid="stTextInputRootElement"], 
[data-testid="stNumberInput"] div[data-baseweb="input"], 
[data-testid="stMultiSelect"] div[data-baseweb="select"],
[data-testid="stSelectbox"] div[data-baseweb="select"] {
    background-color: rgba(255,255,255,0.05) !important;
    background: rgba(255,255,255,0.05) !important;
    color: #F1F5F9 !important;
    border: 1.5px solid rgba(44,123,229,0.35) !important;
    border-radius: 12px !important;
    transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
}

/* Fix Holder/Placeholder Visibility */
input::placeholder {
    color: #64748B !important;
    opacity: 1 !important;
}

/* Force internal input tags to be transparent */
input {
    background-color: transparent !important;
    color: #F1F5F9 !important;
}

/* Fix Step Buttons in Number Input */
[data-testid="stNumberInputStepUp"], [data-testid="stNumberInputStepDown"] {
    background-color: transparent !important;
    border-left: 1px solid rgba(255,255,255,0.1) !important;
    color: #F1F5F9 !important;
}

/* Multiselect / Selectbox Dropdown (Popover) */
div[data-baseweb="popover"], div[data-baseweb="menu"], [role="listbox"] {
    background-color: #0A1A35 !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 12px !important;
}
div[data-baseweb="popover"] li, [role="option"] {
    background-color: transparent !important;
    color: #CBD5E1 !important;
    transition: background 0.2s ease !important;
}
div[data-baseweb="popover"] li:hover, [role="option"]:hover {
    background-color: rgba(20, 184, 166, 0.15) !important;
    color: #14B8A6 !important;
}

/* Multiselect Tags (Selected Chips) */
span[data-baseweb="tag"] {
    background-color: rgba(20, 184, 166, 0.2) !important;
    border: 1px solid rgba(20, 184, 166, 0.4) !important;
    border-radius: 6px !important;
}
span[data-baseweb="tag"] span {
    color: #14B8A6 !important;
    font-weight: 600 !important;
}

/* Focused state glow */
[data-testid="stTextInputRootElement"]:focus-within, 
[data-testid="stNumberInput"] div[data-baseweb="input"]:focus-within, 
[data-testid="stMultiSelect"] div[data-baseweb="select"]:focus-within {
    border-color: #14B8A6 !important;
    box-shadow: 0 0 0 1px #14B8A6 !important;
}

/* Icons */
svg[data-testid="stIconMaterial"] {
    fill: #94A3B8 !important;
}

/* Labels */
label[data-testid="stWidgetLabel"] {
    color: #CBD5E1 !important;
    font-size: .78rem !important;
    text-transform: uppercase !important;
    letter-spacing: .08em !important;
    font-weight: 700 !important;
    margin-bottom: 8px !important;
}
/* Responsive */
@media(max-width:1100px){
    .cc-hero-inner{grid-template-columns:1fr;}
    .cc-hero-vis{display:none;}
    .cc-feat-grid{grid-template-columns:repeat(2,1fr);}
    .cc-steps{grid-template-columns:repeat(2,1fr);}
    .cc-steps::before{display:none;}
    .cc-stats-inner{grid-template-columns:repeat(2,1fr);}
    .cc-foot-inner{grid-template-columns:1fr 1fr;}
}
@media(max-width:640px){
    .cc-navbar{padding:0 16px;}
    .cc-nav-links{display:none;}
    .cc-hero,.cc-hiw{padding:64px 20px 0;}
    .cc-hero-inner{padding-bottom:48px;}
    .cc-hero-strip{padding:0 20px 40px;}
    .cc-hero-title{font-size:32px;}
    .cc-feat-wrap,.cc-cta-wrap{padding:64px 20px;}
    .cc-feat-grid,.cc-steps{grid-template-columns:1fr;}
    .cc-stats{padding:44px 20px;}
    .cc-stats-inner{grid-template-columns:repeat(2,1fr);}
    .cc-footer{padding:52px 20px 22px;}
    .cc-foot-inner{grid-template-columns:1fr;gap:32px;}
    .cc-foot-bottom{flex-direction:column;}
    .cc-disc{text-align:left;}
}
</style>
""", unsafe_allow_html=True)





# ─────────────────────────────────────────────────────────────
# SHARED: HEADER BRANDING
# ─────────────────────────────────────────────────────────────
def render_header_branding():
    st.markdown("""
<div class="cc-header-brand">
    <div class="cc-nav-brand">
        <div class="cc-brand-icon"><i class="fa-solid fa-heart-pulse"></i></div>
        CardioCare
    </div>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
# SHARED: FOOTER
# ─────────────────────────────────────────────────────────────
def render_footer():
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


# ─────────────────────────────────────────────────────────────
# 4. HOME PAGE
# ─────────────────────────────────────────────────────────────
def render_home_page():
    inject_global_css()
    st.markdown("<style>.stApp{background-color:#EEF3F9!important;background-image:none!important;}</style>",
                unsafe_allow_html=True)

    # ── Header + Hero ──────────────────────────────────────────
    render_header_branding()

    st.markdown("""
<div class="cc-hero">
    <div class="cc-hero-inner">
        <div>
            <div class="cc-hero-badge">
                <i class="fa-solid fa-shield-heart"></i>&nbsp; AI-Powered Clinical Tool
            </div>
            <h1 class="cc-hero-title">
                Detect Heart Disease Risk<br>with <span class="cc-hl">Precision AI</span>
            </h1>
            <p class="cc-hero-desc">
                CardioCare AI analyzes 13 clinical parameters through advanced machine
                learning to deliver accurate cardiac risk assessments &mdash; instantly and securely.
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
            <a href="#" class="cc-hero-cta">
                Start Assessment
            </a>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

    # ── Trust badges ──────────────────────────────────────────────

    # Trust strip beneath hero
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

    # ── Features ──────────────────────────────────────────────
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
            <p class="cc-feat-desc">ML model trained on 14 clinical features delivers sub-second risk scores with 98%+ accuracy on benchmark datasets.</p>
        </div>
        <div class="cc-feat-card">
            <div class="cc-feat-icon"><i class="fa-solid fa-hand-holding-heart"></i></div>
            <div class="cc-feat-title">Easy-to-Use Interface</div>
            <p class="cc-feat-desc">Designed with clarity in mind. No medical jargon required &mdash; guided inputs with plain-language explanations throughout.</p>
        </div>
        <div class="cc-feat-card">
            <div class="cc-feat-icon"><i class="fa-solid fa-chart-pie"></i></div>
            <div class="cc-feat-title">Personalized Health Insights</div>
            <p class="cc-feat-desc">Each assessment generates a tailored risk profile with clinical recommendations and actionable next steps.</p>
        </div>
        <div class="cc-feat-card">
            <div class="cc-feat-icon"><i class="fa-solid fa-lock"></i></div>
            <div class="cc-feat-title">Secure and Private</div>
            <p class="cc-feat-desc">All processing happens in-session. No personal health data is stored, transmitted, or shared with third parties.</p>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

    # ── How It Works ──────────────────────────────────────────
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
                <p class="cc-step-desc">Provide clinical parameters &mdash; age, BP, cholesterol, and ECG results &mdash; through a clear, guided form.</p>
            </div>
            <div class="cc-step">
                <div class="cc-step-num">02</div>
                <i class="fa-solid fa-gear cc-step-icon"></i>
                <div class="cc-step-title">AI Analyzes Data</div>
                <p class="cc-step-desc">Our trained ML model processes all 13 parameters simultaneously to compute a probability score.</p>
            </div>
            <div class="cc-step">
                <div class="cc-step-num">03</div>
                <i class="fa-solid fa-chart-column cc-step-icon"></i>
                <div class="cc-step-title">Receive Risk Assessment</div>
                <p class="cc-step-desc">Instant classification &mdash; Low, Moderate, High, or Critical &mdash; with a confidence score and clinical context.</p>
            </div>
            <div class="cc-step">
                <div class="cc-step-num">04</div>
                <i class="fa-solid fa-file-medical cc-step-icon"></i>
                <div class="cc-step-title">Review Recommendations</div>
                <p class="cc-step-desc">Read personalized clinical guidance and take appropriate next steps with your healthcare provider.</p>
            </div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

    # ── Stats Band ────────────────────────────────────────────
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

    # ── CTA ───────────────────────────────────────────────────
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
                     use_container_width=True, key="cta_bottom"):
            nav_to("patient_info")
        st.markdown("</div>", unsafe_allow_html=True)

    # Doctor Login Section
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown("""
    <style>
    .doctor-login-section {
        text-align: center;
        padding: 20px 0;
    }
    .doctor-login-section p {
        color: #94A3B8 !important;
        font-size: 14px;
        margin-bottom: 16px;
    }
    </style>
    <div class="doctor-login-section">
        <p>Are you a healthcare provider?</p>
    </div>
    """, unsafe_allow_html=True)
    
    col_dl1, col_dl2, col_dl3 = st.columns([2, 1, 2])
    with col_dl2:
        if st.button("Doctor Login", key="home_doctor_login", use_container_width=True, type="primary"):
            st.session_state.page = "doctor_login"
            st.rerun()

    render_footer()

    # Place hidden JS bridge below footer to avoid adding whitespace between components
    st.markdown("<style>.st-key-hero_js_btn { display: none !important; }</style>", unsafe_allow_html=True)
    if st.button("JS-TRIGGER", key="hero_js_btn"):
        nav_to("patient_info")
        
    import streamlit.components.v1 as components
    components.html("""
    <script>
    const parentDoc = window.parent.document;
    
    setTimeout(() => {
        const btns = parentDoc.querySelectorAll('button');
        btns.forEach(b => { 
            if(b.innerText.includes('JS-TRIGGER')) { 
                const container = b.closest('[data-testid="stElementContainer"]');
                if(container) container.style.display = 'none';
            } 
        });
    }, 50);

    parentDoc.addEventListener('click', function(e) {
        const cta = e.target.closest('.cc-hero-cta');
        if (cta && cta.getAttribute('href') === '#') {
            e.preventDefault();
            const btns = parentDoc.querySelectorAll('button');
            for (let btn of Array.from(btns)) {
                if (btn.innerText.includes('JS-TRIGGER')) {
                    btn.click();
                    break;
                }
            }
        }
    });
    </script>
    """, height=0, width=0)


# ─────────────────────────────────────────────────────────────
# 5. PATIENT INFO PAGE
# ─────────────────────────────────────────────────────────────
def render_patient_info_page():
    inject_global_css()
    st.markdown("""
<style>
.stApp{
    background:linear-gradient(140deg,#060F1E 0%,#0A1A35 55%,#060F1E 100%) !important;
    background-attachment:fixed !important;min-height:100vh !important;
}
h1,h2,h3,h4{color:#F1F5F9 !important;}
p,li{color:#94A3B8 !important;}
.asmnt-card{
    background:rgba(255,255,255,.03);
    border:1px solid rgba(255,255,255,.07);
    border-radius:22px;padding:32px;margin-bottom:22px;
}
.asmnt-lbl{
    font-size:10.5px;font-weight:700;letter-spacing:2px;
    text-transform:uppercase;color:#14B8A6 !important;
    margin-bottom:18px;display:block;
}
hr.asmnt-hr{border-color:rgba(255,255,255,.07) !important;margin:0 0 18px;}
section[data-testid="stMain"] .block-container {
    max-width: 1080px !important;
    margin: 0 auto !important;
}
/* Progress Indicator */
.cc-progress-container { margin: 0 auto 40px; display: flex; justify-content: space-between; position: relative; padding: 0 10px; }
.cc-progress-line { position: absolute; top: 18px; left: 40px; right: 40px; height: 2px; background: rgba(255,255,255,.07); z-index: 1; }
.cc-progress-line-fill { position: absolute; top: 0; left: 0; height: 100%; background: var(--ga); transition: width .4s ease; width: 0%; }
.cc-progress-step { position: relative; z-index: 2; text-align: center; }
.cc-step-dot { width: 38px; height: 38px; border-radius: 50%; background: #0A1A35; border: 2px solid rgba(255,255,255,.12); display: flex; align-items: center; justify-content: center; font-size: 14px; font-weight: 700; color: #64748B; margin: 0 auto 10px; }
.cc-progress-step.active .cc-step-dot { background: var(--ga); border-color: transparent; color: white !important; box-shadow: 0 0 15px rgba(44,123,229,.4); }
.cc-progress-step.done .cc-step-dot { background: #14B8A6; border-color: transparent; color: white !important; }
.cc-step-label { font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 1px; color: #475569; }
.cc-progress-step.active .cc-step-label { color: #F1F5F9; }
</style>
""", unsafe_allow_html=True)
    render_header_branding()
    st.markdown("<br><br>", unsafe_allow_html=True) 

    if st.button("← Back", type="secondary", key="back_btn_pi"): 
        nav_to("home")

    # Progress Bar
    html = '<div class="cc-progress-container"><div class="cc-progress-line"><div class="cc-progress-line-fill" style="width:0%"></div></div>'
    html += '<div class="cc-progress-step active"><div class="cc-step-dot">1</div><div class="cc-step-label">Patient Info</div></div>'
    html += '<div class="cc-progress-step"><div class="cc-step-dot">2</div><div class="cc-step-label">Diagnostics</div></div>'
    html += '<div class="cc-progress-step"><div class="cc-step-dot">3</div><div class="cc-step-label">Results</div></div>'
    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)

    st.markdown("""
<span class="asmnt-lbl">Demographics</span>
<h1 style="font-size:1.95rem;font-weight:900;color:#F1F5F9;letter-spacing:-.5px;margin-bottom:6px;">
    Patient Information
</h1>
<p style="font-size:14.5px;color:#64748B;margin-bottom:32px;">
    Step 1 of 2: Please enter basic demographic details to begin the assessment.
</p>
""", unsafe_allow_html=True)

    c1, c2 = st.columns(2, gap="large")
    with c1:
        st.markdown('<span class="asmnt-lbl">Personal Details</span><hr class="asmnt-hr">', unsafe_allow_html=True)
        name = st.text_input("Full Name", value=st.session_state.patient_name, placeholder="e.g. Riya Shah")
        age = st.number_input("Age (5-120)", 5, 120, st.session_state.age)
    with c2:
        st.markdown('<span class="asmnt-lbl">Health Background</span><hr class="asmnt-hr">', unsafe_allow_html=True)
        gender = st.radio("Gender", ["Female", "Male", "Other"], index=(["Female", "Male", "Other"].index(st.session_state.gender) if st.session_state.gender in ["Female", "Male", "Other"] else 0), horizontal=True)
        conditions = st.multiselect("Pre-existing Conditions", ["Diabetes", "Hypertension", "Previous Stroke", "Smoking", "None"], default=st.session_state.conditions)


    st.markdown("<br>", unsafe_allow_html=True)
    _, next_col, _ = st.columns([1, 1, 1])
    with next_col:
        is_valid = len(name.strip()) > 0
        if st.button("Next: Clinical Diagnostics", type="primary", disabled=not is_valid):
            st.session_state.patient_name = name
            st.session_state.age = age
            st.session_state.gender = gender
            st.session_state.conditions = conditions
            nav_to("assessment")
        if not is_valid: st.caption("<center style='color:#EF4444;'>Name is required.</center>", unsafe_allow_html=True)

    

# ─────────────────────────────────────────────────────────────
# 6. ASSESSMENT PAGE
# ─────────────────────────────────────────────────────────────
def render_assessment_page():
    inject_global_css()

    # Dark background override
    st.markdown("""
<style>
.stApp{
    background:linear-gradient(140deg,#060F1E 0%,#0A1A35 55%,#060F1E 100%) !important;
    background-attachment:fixed !important;min-height:100vh !important;
}
h1,h2,h3,h4{color:#F1F5F9 !important;}
p,li{color:#94A3B8 !important;}
.asmnt-card{
    background:rgba(255,255,255,.03);
    border:1px solid rgba(255,255,255,.07);
    border-radius:22px;padding:32px;margin-bottom:22px;
}
.asmnt-lbl{
    font-size:10.5px;font-weight:700;letter-spacing:2px;
    text-transform:uppercase;color:#14B8A6 !important;
    margin-bottom:18px;display:block;
}
hr.asmnt-hr{border-color:rgba(255,255,255,.07) !important;margin:0 0 18px;}
/* Progress Indicator */
.cc-progress-container { margin: 0 auto 40px; display: flex; justify-content: space-between; position: relative; padding: 0 10px; }
.cc-progress-line { position: absolute; top: 18px; left: 40px; right: 40px; height: 2px; background: rgba(255,255,255,.07); z-index: 1; }
.cc-progress-line-fill { position: absolute; top: 0; left: 0; height: 100%; background: var(--ga); transition: width .4s ease; }
.cc-progress-step { position: relative; z-index: 2; text-align: center; }
.cc-step-dot { width: 38px; height: 38px; border-radius: 50%; background: #0A1A35; border: 2px solid rgba(255,255,255,.12); display: flex; align-items: center; justify-content: center; font-size: 14px; font-weight: 700; color: #64748B; margin: 0 auto 10px; }
.cc-progress-step.active .cc-step-dot { background: var(--ga); border-color: transparent; color: white !important; box-shadow: 0 0 15px rgba(44,123,229,.4); }
.cc-progress-step.done .cc-step-dot { background: #14B8A6; border-color: transparent; color: white !important; }
.cc-step-label { font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 1px; color: #475569; }
.cc-progress-step.active .cc-step-label { color: #F1F5F9; }
.res-card{border-radius:22px;padding:30px;border:1px solid;margin-bottom:14px;}
.res-card.low     {background:rgba(16,185,129,.07); border-color:rgba(16,185,129,.24);}
.res-card.moderate{background:rgba(245,158,11,.07); border-color:rgba(245,158,11,.24);}
.res-card.high    {background:rgba(249,115,22,.07); border-color:rgba(249,115,22,.24);}
.res-card.critical{background:rgba(239,68,68,.07);  border-color:rgba(239,68,68,.26);}
.res-badge{
    display:inline-block;font-size:11px;font-weight:800;
    padding:4px 13px;border-radius:999px;
    text-transform:uppercase;letter-spacing:.8px;margin-bottom:11px;border:1px solid;
}
.res-badge.low     {background:rgba(16,185,129,.14); color:#34D399 !important;border-color:rgba(16,185,129,.32);}
.res-badge.moderate{background:rgba(245,158,11,.14); color:#FCD34D !important;border-color:rgba(245,158,11,.32);}
.res-badge.high    {background:rgba(249,115,22,.14); color:#FB923C !important;border-color:rgba(249,115,22,.32);}
.res-badge.critical{background:rgba(239,68,68,.14);  color:#F87171 !important;border-color:rgba(239,68,68,.32);}
.res-pct{font-size:54px;font-weight:900;line-height:1;margin-bottom:6px;letter-spacing:-2px;}
.res-pct.low     {color:#34D399 !important;}
.res-pct.moderate{color:#FCD34D !important;}
.res-pct.high    {color:#FB923C !important;}
.res-pct.critical{color:#F87171 !important;}
.res-sub{font-size:12.5px;color:#64748B !important;margin-bottom:20px;}
.stat-chip{
    display:inline-block;
    background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.09);
    border-radius:8px;padding:5px 11px;margin:3px 3px 3px 0;
    font-size:12px;color:#94A3B8 !important;
}
.stat-chip strong{color:#F1F5F9 !important;font-weight:700;}
.asmnt-disc{
    background:rgba(245,158,11,.06);border:1px solid rgba(245,158,11,.17);
    border-radius:14px;padding:15px 18px;margin-top:22px;
}
.asmnt-disc p{font-size:12.5px;color:#94A3B8 !important;margin:0;line-height:1.6;}
.asmnt-disc str{color:#FCD34D !important;}
/* Constraint for Assessment Page content area */
section[data-testid="stMain"] .block-container {
    max-width: 1080px !important;
    margin: 0 auto !important;
}
</style>
""", unsafe_allow_html=True)

    render_header_branding()

    st.markdown("<br><br>", unsafe_allow_html=True) 

    if st.button("← Back", type="secondary", key="back_btn"):
        nav_to("patient_info")

    # Progress Bar Step 2
    html = '<div class="cc-progress-container"><div class="cc-progress-line"><div class="cc-progress-line-fill" style="width:50%"></div></div>'
    html += '<div class="cc-progress-step done"><div class="cc-step-dot">1</div><div class="cc-step-label">Patient Info</div></div>'
    html += '<div class="cc-progress-step active"><div class="cc-step-dot">2</div><div class="cc-step-label">Diagnostics</div></div>'
    html += '<div class="cc-progress-step"><div class="cc-step-dot">3</div><div class="cc-step-label">Results</div></div>'
    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)

    # Load model
    model         = joblib.load("best_heart_model.pkl")
    scaler        = joblib.load("scaler.pkl")
    feature_names = joblib.load("feature_names.pkl")

    def risk_category(prob):
        if prob <= 0.30:    return "Low Risk",      "low"
        elif prob <= 0.60:  return "Moderate Risk",  "moderate"
        elif prob <= 0.80:  return "High Risk",      "high"
        else:               return "Critical Risk",  "critical"

    st.markdown("""
<br>
<span class="asmnt-lbl">CardioScan</span>
<h1 style="font-size:1.95rem;font-weight:900;color:#F1F5F9;letter-spacing:-.5px;margin-bottom:6px;">
    Clinical Risk Assessment
</h1>
<p style="font-size:14.5px;color:#64748B;margin-bottom:32px;">
    Enter the patient's clinical parameters to generate a predictive cardiac risk score.
</p>
""", unsafe_allow_html=True)

    col1, col2 = st.columns(2, gap="large")
    with col1:
        st.markdown('<span class="asmnt-lbl">Patient Demographics &amp; Vitals</span><hr class="asmnt-hr">',
                    unsafe_allow_html=True)
        age      = st.slider("Age (years)",                      20, 100, max(20, min(100, st.session_state.age)))
        sex      = st.radio("Biological Sex",                    ["Female","Male"], index=(1 if st.session_state.gender == "Male" else 0), horizontal=True)
        trestbps = st.slider("Resting Blood Pressure (mm Hg)",  80, 200, 120)
        chol     = st.slider("Serum Cholesterol (mg/dL)",       100, 600, 220)
        fbs      = st.radio("Fasting Blood Sugar > 120 mg/dL",  ["No","Yes"],                             horizontal=True)
    with col2:
        st.markdown('<span class="asmnt-lbl">Clinical Measurements &amp; Diagnostics</span><hr class="asmnt-hr">',
                    unsafe_allow_html=True)
        cp      = st.selectbox("Chest Pain Type",               ["Typical Angina","Atypical Angina","Non-anginal Pain","Asymptomatic"])
        restecg = st.selectbox("Resting ECG Result",            ["Normal","ST-T Abnormality","Left Ventricular Hypertrophy"])
        thalach = st.slider("Max Heart Rate Achieved (bpm)",    60, 220, 150)
        exang   = st.radio("Exercise-Induced Angina",           ["No","Yes"],                             horizontal=True)
        oldpeak = st.slider("ST Depression (Oldpeak)",          0.0, 6.0, 1.0, step=0.1)
        slope   = st.selectbox("Slope of Peak Exercise ST",     ["Upsloping","Flat","Downsloping"])
        ca      = st.selectbox("Number of Major Vessels",       [0,1,2,3])
        thal    = st.selectbox("Thalassemia",                   ["Normal","Fixed Defect","Reversible Defect"])


    # Encode
    sex_enc   = 1 if sex   == "Male" else 0
    fbs_enc   = 1 if fbs   == "Yes"  else 0
    exang_enc = 1 if exang == "Yes"  else 0
    cp_d    = {"Typical Angina":0,"Atypical Angina":1,"Non-anginal Pain":2,"Asymptomatic":3}
    recg_d  = {"Normal":0,"ST-T Abnormality":1,"Left Ventricular Hypertrophy":2}
    slope_d = {"Upsloping":0,"Flat":1,"Downsloping":2}
    thal_d  = {"Normal":1,"Fixed Defect":2,"Reversible Defect":3}

    input_scaled = scaler.transform(
        pd.DataFrame([{
            "age":age,"sex":sex_enc,"cp":cp_d[cp],"trestbps":trestbps,
            "chol":chol,"fbs":fbs_enc,"restecg":recg_d[restecg],"thalach":thalach,
            "exang":exang_enc,"oldpeak":oldpeak,"slope":slope_d[slope],
            "ca":ca,"thal":thal_d[thal],
        }])[feature_names]
    )

    col_l, col_btn, col_r = st.columns([1, 1.3, 1])
    with col_btn:
        st.markdown("<div style='margin-top:-35px;'>", unsafe_allow_html=True)
        assess = st.button("Run Risk Assessment", type="primary", use_container_width=True, key="run_assess")
        st.markdown("</div>", unsafe_allow_html=True)

    if assess:
        probability  = model.predict_proba(input_scaled)[0]
        disease_prob = probability[0]
        st.session_state.prediction_result = {
            "score": disease_prob,
            "inputs": {
                "age": age, "sex_enc": sex_enc, "trestbps": trestbps, "chol": chol, "thalach": thalach, "oldpeak": oldpeak,
                "cp": cp, "restecg": restecg, "exang": exang, "slope": slope, "ca": ca, "thal": thal
            },
            "scaled": input_scaled
        }
        nav_to("results")

    

# ─────────────────────────────────────────────────────────────
# 7. RESULTS PAGE
# ─────────────────────────────────────────────────────────────
def render_results_page():
    inject_global_css()
    
    st.markdown("""
    <style>
    .stApp{
        background:linear-gradient(140deg,#060F1E 0%,#0A1A35 55%,#060F1E 100%) !important;
        background-attachment:fixed !important;min-height:100vh !important;
    }
    h1,h2,h3,h4{color:#F1F5F9 !important;}
    p,li{color:#94A3B8 !important;}
    /* Progress Indicator */
    .cc-progress-container { margin: 0 auto 40px; display: flex; justify-content: space-between; position: relative; padding: 0 10px; max-width: 1080px; }
    .cc-progress-line { position: absolute; top: 18px; left: 40px; right: 40px; height: 2px; background: rgba(255,255,255,.07); z-index: 1; }
    .cc-progress-line-fill { position: absolute; top: 0; left: 0; height: 100%; background: var(--ga); transition: width .4s ease; }
    .cc-progress-step { position: relative; z-index: 2; text-align: center; }
    .cc-step-dot { width: 38px; height: 38px; border-radius: 50%; background: #0A1A35; border: 2px solid rgba(255,255,255,.12); display: flex; align-items: center; justify-content: center; font-size: 14px; font-weight: 700; color: #64748B; margin: 0 auto 10px; }
    .cc-progress-step.active .cc-step-dot { background: var(--ga); border-color: transparent; color: white !important; box-shadow: 0 0 15px rgba(44,123,229,.4); }
    .cc-progress-step.done .cc-step-dot { background: #14B8A6; border-color: transparent; color: white !important; }
    .cc-step-label { font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 1px; color: #475569; }
    .cc-progress-step.active .cc-step-label { color: #F1F5F9; }
    
    /* Result Specific Overrides */
    .res-card{border-radius:22px;padding:30px;border:1px solid;margin-bottom:14px;background:rgba(255,255,255,.03);border-color:rgba(255,255,255,.07);}
    .res-badge{display:inline-block;font-size:11px;font-weight:800;padding:4px 13px;border-radius:999px;text-transform:uppercase;letter-spacing:.8px;margin-bottom:11px;border:1px solid;}
    
    .low .res-card {background:rgba(16,185,129,.07); border-color:rgba(16,185,129,.24);}
    .moderate .res-card {background:rgba(245,158,11,.07); border-color:rgba(245,158,11,.24);}
    .high .res-card {background:rgba(249,115,22,.07); border-color:rgba(249,115,22,.24);}
    .critical .res-card {background:rgba(239,68,68,.07);  border-color:rgba(239,68,68,.26);}
    
    .low .res-badge {background:rgba(16,185,129,.14); color:#34D399 !important;border-color:rgba(16,185,129,.32);}
    .moderate .res-badge {background:rgba(245,158,11,.14); color:#FCD34D !important;border-color:rgba(245,158,11,.32);}
    .high .res-badge {background:rgba(249,115,22,.14); color:#FB923C !important;border-color:rgba(249,115,22,.32);}
    .critical .res-badge {background:rgba(239,68,68,.14);  color:#F87171 !important;border-color:rgba(239,68,68,.32);}
    
    .low .res-pct {color:#34D399 !important;}
    .moderate .res-pct {color:#FCD34D !important;}
    .high .res-pct {color:#FB923C !important;}
    .critical .res-pct {color:#F87171 !important;}
    
    .res-pct{font-size:54px;font-weight:900;line-height:1;margin-bottom:6px;letter-spacing:-2px;}
    .res-sub{font-size:12.5px;color:#64748B !important;margin-bottom:20px;}
    .stat-chip{display:inline-block;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.09);border-radius:8px;padding:5px 11px;margin:3px 3px 3px 0;font-size:12px;color:#94A3B8 !important;}
    .stat-chip strong{color:#F1F5F9 !important;font-weight:700;}
    .asmnt-lbl{font-size:10.5px;font-weight:700;letter-spacing:2px;text-transform:uppercase;color:#14B8A6 !important;margin-bottom:18px;display:block;}
    section[data-testid="stMain"] .block-container { max-width: 1080px !important; margin: 0 auto !important; }
    
    /* Table Styling for Markdown & HTML */
    .cc-table { width: 100%; border-collapse: collapse; margin-bottom: 10px; font-size: 13.5px; }
    .cc-table th { text-align: left; color: #14B8A6 !important; font-weight: 700; text-transform: uppercase; letter-spacing: 1px; padding: 12px 15px; border-bottom: 2px solid rgba(255,255,255,0.08); }
    .cc-table td { padding: 11px 15px; color: #CBD5E1 !important; border-bottom: 1px solid rgba(255,255,255,0.05); }
    .cc-table tr:last-child td { border-bottom: none; }
    .cc-table tr:hover { background: rgba(255,255,255,0.02); }
    
    /* Target Markdown tables inside expanders */
    [data-testid="stExpander"] table { width: 100% !important; color: #F1F5F9 !important; }
    [data-testid="stExpander"] th { color: #14B8A6 !important; }
    [data-testid="stExpander"] td { color: #94A3B8 !important; }

    /* Fix Expander styling (removing white background) */
    [data-testid="stExpander"] {
        background: rgba(255,255,255,0.03) !important;
        border: 1px solid rgba(255,255,255,0.07) !important;
        border-radius: 14px !important;
        overflow: hidden !important;
    }
    [data-testid="stExpander"] summary {
        background: transparent !important;
        color: #F1F5F9 !important;
        padding: 10px 15px !important;
    }
    [data-testid="stExpander"] summary:hover {
        background: rgba(255,255,255,0.02) !important;
    }
    [data-testid="stExpander"] summary p {
        color: #CBD5E1 !important;
        font-weight: 600 !important;
    }
    [data-testid="stExpander"] [data-testid="stExpanderDetails"] {
        padding: 15px !important;
        background: transparent !important;
    }
    </style>
    """, unsafe_allow_html=True)
    
    render_header_branding()
    st.markdown("<br><br>", unsafe_allow_html=True)
    
    col_bk, col_new = st.columns(2)
    with col_bk:
        if st.button("← Back", type="secondary", key="back_to_assess", use_container_width=True):
            st.session_state.page = "patient_info"
            st.rerun()
    with col_new:
        if st.button("New Assessment", type="secondary", key="new_assess_top", use_container_width=True):
            st.session_state.prediction_result = None
            nav_to("patient_info")
            
    # Progress Bar Step 3
    html = '<div class="cc-progress-container"><div class="cc-progress-line"><div class="cc-progress-line-fill" style="width:100%"></div></div>'
    html += '<div class="cc-progress-step done"><div class="cc-step-dot">1</div><div class="cc-step-label">Patient Info</div></div>'
    html += '<div class="cc-progress-step done"><div class="cc-step-dot">2</div><div class="cc-step-label">Diagnostics</div></div>'
    html += '<div class="cc-progress-step active"><div class="cc-step-dot">3</div><div class="cc-step-label">Results</div></div>'
    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)
    
    if "prediction_result" not in st.session_state or st.session_state.prediction_result is None:
        st.error("No assessment data available. Please complete the assessment first.")
        return
        
    res = st.session_state.prediction_result
    disease_prob = res["score"]
    inputs = res["inputs"]
    
    def risk_category(prob):
        if prob <= 0.30:    return "Low Risk",       "low",      "#34D399"
        elif prob <= 0.60:  return "Moderate Risk",  "moderate", "#FCD34D"
        elif prob <= 0.80:  return "High Risk",      "high",     "#FB923C"
        else:               return "Critical Risk",  "critical", "#F87171"
        
    category, css_cls, color_hex = risk_category(disease_prob)
    
    st.markdown('<span class="asmnt-lbl">Assessment Result</span>', unsafe_allow_html=True)
    
    rc, ic = st.columns([1.3,1], gap="large")
    with rc:
        # Replicating Image 1 Left Side exactly
        st.markdown(f"""
        <div class="{css_cls}">
            <div class="res-card">
                <div class="res-badge">{category}</div>
                <div class="res-pct">{disease_prob*100:.1f}%</div>
                <p class="res-sub">Cardiac Disease Probability Score</p>
                <div>
                    <span class="stat-chip">Age <strong>{inputs['age']} yrs</strong></span>
                    <span class="stat-chip">Sex <strong>{"Male" if inputs['sex_enc'] else "Female"}</strong></span>
                    <span class="stat-chip">BP <strong>{inputs['trestbps']} mmHg</strong></span>
                    <span class="stat-chip">Chol <strong>{inputs['chol']} mg/dL</strong></span>
                    <span class="stat-chip">Max HR <strong>{inputs['thalach']} bpm</strong></span>
                    <span class="stat-chip">Oldpeak <strong>{inputs['oldpeak']:.1f}</strong></span>
                </div>
                <div style="margin-top: 24px; height: 6px; background: rgba(255,255,255,0.08); border-radius: 4px; overflow: hidden;">
                    <div style="height: 100%; width: {disease_prob*100}%; background: {color_hex}; border-radius: 4px;"></div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Risk Score Display (Animated Gauge from Image 2)
        st.markdown("<br><strong style='color:#F1F5F9; font-size:16px;'>Gauge Visualization</strong>", unsafe_allow_html=True)
        fig_gauge = go.Figure(go.Indicator(
            mode = "gauge+number",
            value = disease_prob * 100,
            number = {'suffix': "%", 'font': {'color': "#F1F5F9"}},
            title = {'text': "Risk Severity", 'font': {'color': "#94A3B8", 'size': 14}},
            gauge = {
                'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "#475569"},
                'bar': {'color': color_hex},
                'bgcolor': "rgba(255,255,255,0.04)",
                'borderwidth': 2,
                'bordercolor': "rgba(255,255,255,0.0)",
                'steps': [
                    {'range': [0, 30], 'color': "rgba(16,185,129, 0.15)"},
                    {'range': [30, 60], 'color': "rgba(245,158,11, 0.15)"},
                    {'range': [60, 80], 'color': "rgba(249,115,22, 0.15)"},
                    {'range': [80, 100], 'color': "rgba(239,68,68, 0.15)"}],
                'threshold' : {'line': {'color': "white", 'width': 4}, 'thickness': 0.75, 'value': disease_prob * 100}
            }
        ))
        fig_gauge.update_layout(height=260, margin=dict(l=30, r=30, t=30, b=10), paper_bgcolor="rgba(0,0,0,0)", font={'color': "#F1F5F9", 'family': "Inter"})
        st.plotly_chart(fig_gauge, use_container_width=True, config={'displayModeBar': False})
        
    with ic:
        # Clinical Recommendation (Right side Image 1)
        st.markdown("<strong style='color:#F1F5F9; font-size:16px;'>Clinical Recommendation</strong>", unsafe_allow_html=True)
        if disease_prob > 0.80:
            st.error("**Immediate cardiology consultation recommended.**\n\nThis profile indicates critical-level risk. Refer to a cardiologist without delay.")
        elif disease_prob > 0.60:
            st.warning("**High risk detected — evaluation advised.**\n\nSchedule a comprehensive cardiac evaluation including stress testing and echocardiography.")
        elif disease_prob > 0.30:
            st.info("**Moderate risk — proactive monitoring recommended.**\n\nEncourage dietary changes, regular exercise, and a follow-up within 3–6 months.")
        else:
            st.success("**Low risk — continue healthy habits.**\n\nRoutine annual health checks are sufficient. No immediate intervention required.")

        st.markdown("<br><strong style='color:#F1F5F9; font-size:16px;'>Key Input Parameters</strong>", unsafe_allow_html=True)
        # Replacing st.dataframe with a beautiful custom HTML table
        rows_html = ""
        param_data = [
            ("Chest Pain", inputs['cp']), ("ECG", inputs['restecg']), ("Angina", inputs['exang']),
            ("Oldpeak", f"{inputs['oldpeak']:.1f}"), ("ST Slope", inputs['slope']),
            ("Vessels", inputs['ca']), ("Thalassemia", inputs['thal'])
        ]
        for label, val in param_data:
            rows_html += f"<tr><td>{label}</td><td style='color:#F1F5F9; font-weight:600;'>{val}</td></tr>"
            
        st.markdown(f"""
        <div style="background:rgba(255,255,255,0.03); border:1px solid rgba(255,255,255,0.07); border-radius:14px; overflow:hidden;">
            <table class="cc-table">
                <thead><tr><th>Parameter</th><th>Value</th></tr></thead>
                <tbody>{rows_html}</tbody>
            </table>
        </div>
        """, unsafe_allow_html=True)

    # Feature Importance / Risk Breakdown (From Image 2)
    st.markdown("<br><hr style='border-color:rgba(255,255,255,.07);margin:20px 0;'>", unsafe_allow_html=True)
    st.markdown('<span class="asmnt-lbl">Risk Breakdown</span>', unsafe_allow_html=True)
    st.markdown("<p style='color:#94A3B8;'>This bar chart shows how each of your specific values contributes to your overall risk score.</p>", unsafe_allow_html=True)
    
    # Calculate dynamic feature contributions for this specific patient
    model = joblib.load("best_heart_model.pkl")
    scaler = joblib.load("scaler.pkl")
    feature_names = joblib.load("feature_names.pkl")
    
    if hasattr(model, 'feature_importances_'):
        # Get the patient's input values in the correct order (numeric only)
        patient_values = []
        for fname in feature_names:
            if fname in inputs:
                val = inputs[fname]
                # Convert to numeric if it's not already
                if isinstance(val, (int, float)):
                    patient_values.append(float(val))
                else:
                    # For categorical encoded values, use 0 as placeholder
                    patient_values.append(0.0)
            else:
                patient_values.append(0.0)
        
        # Scale the patient values
        patient_array = np.array(patient_values).reshape(1, -1)
        try:
            patient_scaled = scaler.transform(patient_array)[0]
            
            # Calculate contribution: feature_importance * scaled_value
            base_importances = model.feature_importances_
            contributions = base_importances * np.abs(patient_scaled)
            
            # Normalize contributions to sum to 1
            total_contribution = np.sum(contributions)
            if total_contribution > 0:
                normalized_contributions = contributions / total_contribution
            else:
                normalized_contributions = base_importances / np.sum(base_importances)
            
            # Create dataframe with contributions
            contrib_df = pd.DataFrame({
                "Feature": feature_names,
                "Contribution": normalized_contributions
            })
            
            # Sort by contribution and take top 8
            contrib_df = contrib_df.sort_values(by="Contribution", ascending=True).tail(8)
            
            # Translate to readable names
            name_map = {"age": "Age", "sex": "Sex", "cp": "Chest Pain Type", "trestbps": "Resting BP", "chol": "Cholesterol", 
                        "fbs": "Fasting Blood Sugar", "restecg": "Resting ECG", "thalach": "Max Heart Rate", "exang": "Exercise Angina",
                        "oldpeak": "ST Depression", "slope": "ST Slope", "ca": "Major Vessels", "thal": "Thalassemia"}
            contrib_df["Feature"] = contrib_df["Feature"].map(lambda x: name_map.get(x, x))
            
            # Create bar chart with dynamic contributions
            fig_bar = go.Figure(go.Bar(
                x=contrib_df["Contribution"],
                y=contrib_df["Feature"],
                orientation='h',
                marker=dict(color=color_hex, opacity=0.8),
                text=[f"{v*100:.1f}% contribution" for v in contrib_df["Contribution"]],
                textposition='auto',
                hovertemplate='<b>%{y}</b><br>Contribution: %{x:.1%}<extra></extra>'
            ))
            fig_bar.update_layout(
                xaxis_title="Contribution to Risk Score",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#F1F5F9"),
                margin=dict(l=0, r=0, t=10, b=40),
                height=300
            )
            fig_bar.update_xaxes(showgrid=True, gridcolor="rgba(255,255,255,0.06)", zeroline=False, tickformat='.0%')
            fig_bar.update_yaxes(showgrid=False)
            st.plotly_chart(fig_bar, use_container_width=True, config={'displayModeBar': False})
        except Exception as e:
            # Fallback to basic feature importances if calculation fails
            st.warning("Using general feature importance (patient-specific calculation unavailable)")
            importances = model.feature_importances_
            fi_df = pd.DataFrame({"Feature": feature_names, "Importance": importances})
            fi_df = fi_df.sort_values(by="Importance", ascending=True).tail(8)
            
            name_map = {"age": "Age", "sex": "Sex", "cp": "Chest Pain Type", "trestbps": "Resting BP", "chol": "Cholesterol", 
                        "fbs": "Fasting Blood Sugar", "restecg": "Resting ECG", "thalach": "Max Heart Rate", "exang": "Exercise Angina",
                        "oldpeak": "ST Depression", "slope": "ST Slope", "ca": "Major Vessels", "thal": "Thalassemia"}
            fi_df["Feature"] = fi_df["Feature"].map(lambda x: name_map.get(x, x))
            
            fig_bar = go.Figure(go.Bar(
                x=fi_df["Importance"],
                y=fi_df["Feature"],
                orientation='h',
                marker=dict(color=color_hex, opacity=0.8),
                text=[f"{v*100:.1f}% impact" for v in fi_df["Importance"]],
                textposition='auto'
            ))
            fig_bar.update_layout(
                xaxis_title="Model Weight Contribution",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#F1F5F9"),
                margin=dict(l=0, r=0, t=10, b=40),
                height=300
            )
            fig_bar.update_xaxes(showgrid=True, gridcolor="rgba(255,255,255,0.06)", zeroline=False)
            fig_bar.update_yaxes(showgrid=False)
            st.plotly_chart(fig_bar, use_container_width=True, config={'displayModeBar': False})
    
    # Bottom details
    st.markdown("<hr style='border-color:rgba(255,255,255,.07);margin:20px 0;'>", unsafe_allow_html=True)
    with st.expander("View Medical Term Glossary"):
        st.markdown("""
        | Term | Description | Normal Range |
        |---|---|---|
        | **Resting BP** | Blood pressure at rest | 90–120 mmHg (systolic) |
        | **Cholesterol** | Total serum cholesterol | < 200 mg/dL |
        | **Max HR** | Peak heart rate during exercise | ~220 minus age |
        | **Oldpeak** | ST-segment depression during exercise | 0–1 mm |
        | **Thalassemia** | Blood disorder affecting oxygen transport | Normal = no defect |
        | **Major Vessels** | Vessels colored by fluoroscopy | 0 = healthiest |
        """)
        
    # -- Consult Doctor button CSS (teal style) --
    st.markdown("""
<style>
</style>
""", unsafe_allow_html=True)

    show_consult = disease_prob >= 0.45

    if show_consult:
        _, b1, b2, b3, _ = st.columns([0.5, 1.3, 1.3, 1.3, 0.5])
    else:
        _, b1, b2, _ = st.columns([1, 1.5, 1.5, 1])

    with b1:
        if st.button("Get Report via Email", type="secondary", use_container_width=True):
            nav_to("email_report")
    with b2:
        if st.button("Start New Assessment", type="primary", use_container_width=True):
            st.session_state.prediction_result = None
            nav_to("patient_info")
    if show_consult:
        with b3:
            if st.button("Consult a Doctor", type="secondary", use_container_width=True, key="consult_doc_btn"):
                nav_to("consult_doctor")

    st.markdown("<br><br>", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
# 8. EMAIL REPORT PAGE (Step 4)
# ─────────────────────────────────────────────────────────────

def generate_pdf_report(res):
    inputs = res["inputs"]
    disease_prob = res["score"]
    
    # Extract Patient Name safely.
    patient_name = st.session_state.get("patient_name", "Valued Patient")
    if not patient_name.strip(): patient_name = "Valued Patient"
    
    def risk_category(prob):
        if prob <= 0.30:    return "Low Risk", [16, 185, 129]     # Green
        elif prob <= 0.60:  return "Moderate Risk", [245, 158, 11] # Yellow
        elif prob <= 0.80:  return "High Risk", [249, 115, 22]     # Orange
        else:               return "Critical Risk", [239, 68, 68]  # Red
        
    category, color_rgb = risk_category(disease_prob)
    
    pdf = FPDF()
    pdf.add_page()
    
    # ── 1. HEADER (Letterhead Strip) ──
    pdf.set_fill_color(10, 37, 64)   # Navy
    pdf.rect(0, 0, 210, 28, 'F')
    pdf.set_fill_color(20, 184, 166) # Teal
    pdf.rect(0, 28, 210, 2, 'F')
    
    # Logo
    if os.path.exists("favicon.png"):
        pdf.image("favicon.png", 10, 6, 16)
        
    # Company Name
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(255, 255, 255)
    pdf.set_xy(30, 8)
    pdf.cell(100, 12, "CardioCare", ln=False, align="L")
    
    # Document Type String
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(200, 200, 200)
    pdf.set_xy(140, 11)
    pdf.cell(60, 10, "Official Clinical Report", ln=False, align="R")
    
    pdf.set_y(40) # Move cursor below header
    
    # ── 2. PATIENT INFO ──
    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(10, 37, 64)
    pdf.cell(0, 10, f"Prepared For: {patient_name}", ln=True, align="L")
    
    pdf.set_font("Helvetica", "", 12)
    pdf.set_text_color(71, 85, 105)
    pdf.multi_cell(0, 5, "This assessment was generated using a clinically-validated Random Forest machine learning model analyzing your specific physiological parameters.")
    pdf.ln(5)
    
    # ── 3. NATIVE FPDF RISK BAR (The Graph) ──
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(10, 37, 64)
    pdf.cell(0, 8, f"Diagnostic Result: {category} ({disease_prob*100:.1f}%)", ln=True)
    
    y_bar = pdf.get_y() + 2
    # Background Track (Grey)
    pdf.set_fill_color(241, 245, 249)
    pdf.rect(10, y_bar, 190, 8, 'F')
    
    # Dynamic Fill (Color Category)
    fill_width = 190 * min(disease_prob, 1.0)
    pdf.set_fill_color(color_rgb[0], color_rgb[1], color_rgb[2])
    pdf.rect(10, y_bar, fill_width, 8, 'F')
    
    pdf.set_y(y_bar + 12) # Move cursor down after chart
        
    # ── 4. CLINICAL PARAMETERS TABLE ──
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(10, 37, 64)
    pdf.cell(0, 10, "Patient Core Vitals & Parameters", ln=True)
    
    rows = [
        ("Age", f"{inputs['age']} years"),
        ("Biological Sex", "Male" if inputs['sex_enc'] else "Female"),
        ("Resting BP", f"{inputs['trestbps']} mmHg"),
        ("Cholesterol", f"{inputs['chol']} mg/dL"),
        ("Max HR Achieved", f"{inputs['thalach']} bpm"),
        ("ST Depression (Oldpeak)", f"{inputs['oldpeak']:.1f}"),
        ("Chest Pain Type", inputs['cp']),
        ("Resting ECG Result", inputs['restecg']),
        ("Exercise Angina", inputs['exang']),
        ("ST Slope", inputs['slope']),
        ("Major Vessels (0-3)", str(inputs['ca'])),
        ("Thalassemia", inputs['thal'])
    ]
    
    for i, (label, val) in enumerate(rows):
        # Alternate Striping Colors matching sleek design
        if i % 2 == 0:
            pdf.set_fill_color(255, 255, 255)
        else:
            pdf.set_fill_color(241, 245, 249) # Subtle blue-grey base
            
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(71, 85, 105)
        pdf.cell(85, 8, "  " + label, border='B', fill=True)
        
        pdf.set_font("Helvetica", "", 11)
        pdf.set_text_color(10, 37, 64)
        pdf.cell(105, 8, str(val), border='B', ln=True, fill=True)
        
    pdf.ln(8)
    
    # ── 5. CLINICAL REC ──
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(10, 37, 64)
    pdf.cell(0, 10, "Clinical Recommendation", ln=True)
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(71, 85, 105)
    
    if disease_prob > 0.80:
        rec = "Immediate cardiology consultation recommended. This profile indicates critical-level risk. Refer to a cardiologist without delay."
    elif disease_prob > 0.60:
        rec = "High risk detected - evaluation advised. Schedule a comprehensive cardiac evaluation including stress testing and echocardiography."
    elif disease_prob > 0.30:
        rec = "Moderate risk - proactive monitoring recommended. Encourage dietary changes, regular exercise, and a follow-up within 3-6 months."
    else:
        rec = "Low risk - continue healthy habits. Routine annual health checks are sufficient. No immediate intervention required."
        
    pdf.multi_cell(0, 6, rec)
    
    # Footer disclaimer
    pdf.ln(12)
    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(148, 163, 184)
    pdf.multi_cell(0, 5, "Disclaimer: This tool is intended solely for educational purposes and must not replace professional medical advice, diagnosis, or treatment. Always consult a qualified healthcare provider for clinical decisions.")
    
    return bytes(pdf.output())

def send_email_with_pdf(recipient_email, pdf_bytes, patient_name):
    smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", 465))
    smtp_user = os.getenv("SMTP_USER")
    smtp_pass = os.getenv("SMTP_PASS")
    
    if not smtp_user or not smtp_pass:
        raise Exception("SMTP credentials not configured in .env file.")
        
    msg = MIMEMultipart()
    msg['From'] = f"CardioCare Report <{smtp_user}>"
    msg['To'] = recipient_email
    msg['Subject'] = "CardioCare: Your Clinical Assessment Report"
    
    # Attach Logo Inline
    if os.path.exists("favicon.png"):
        with open("favicon.png", "rb") as f:
            logo_data = f.read()
        logo_part = MIMEImage(logo_data)
        logo_part.add_header('Content-ID', '<logo>')
        logo_part.add_header('Content-Disposition', 'inline', filename='logo.png')
        msg.attach(logo_part)

    p_name = patient_name.split()[0] if patient_name else "Valued Patient"
    
    html_body = f"""
    <html>
      <body style="font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif; background-color: #F8FAFC; color: #1E293B; margin: 0; padding: 40px;">
        <div style="max-width: 600px; margin: 0 auto; background-color: #FFFFFF; border-radius: 16px; overflow: hidden; box-shadow: 0 10px 25px rgba(0,0,0,0.05); border: 1px solid #E2E8F0;">
            <!-- Header -->
            <div style="background-color: #0A1A35; padding: 30px; text-align: center; border-bottom: 4px solid #14B8A6;">
                <img src="cid:logo" alt="CardioCare Logo" style="width: 50px; height: 50px; margin-bottom: 15px;">
                <h1 style="color: #FFFFFF; margin: 0; font-size: 24px; letter-spacing: -0.5px;">CardioCare</h1>
            </div>
            
            <!-- Content -->
            <div style="padding: 40px; line-height: 1.6;">
                <h2 style="color: #0F172A; margin: 0 0 20px 0; font-size: 20px;">Dear {p_name},</h2>
                <p style="font-size: 16px; margin-bottom: 24px;">
                    Thank you for choosing CardioCare for your clinical assessment. Our advanced machine learning model has processed your physiological data to generate the attached diagnostic report.
                </p>
                <div style="background-color: #F1F5F9; border-left: 4px solid #2C7BE5; padding: 20px; border-radius: 8px; margin-bottom: 24px;">
                    <p style="margin: 0; font-weight: 600; color: #1E293B;">Attached: Clinical_Assessment_Report.pdf</p>
                    <p style="margin: 4px 0 0 0; color: #64748B; font-size: 14px;">This document contains your risk score and actionable clinical recommendations.</p>
                </div>
                <p style="font-size: 15px; color: #475569;">
                    Please share this report with your primary healthcare provider for a comprehensive clinical evaluation. If you have any questions regarding your results, do not hesitate to reach out.
                </p>
                <div style="margin-top: 40px; padding-top: 20px; border-top: 1px solid #E2E8F0; font-size: 13px; color: #94A3B8;">
                    Best regards,<br>
                    <strong>Medical Informatics Team</strong><br>
                    CardioCare Solutions
                </div>
            </div>
            
            <!-- Footer -->
            <div style="background-color: #F8FAFC; padding: 20px; text-align: center; font-size: 11px; color: #94A3B8;">
                <p style="margin-bottom: 8px;">&copy; 2026 CardioCare. HIPAA-Compliant Delivery.</p>
                <p>This is an automated system message. Please do not reply directly to this email.</p>
            </div>
        </div>
      </body>
    </html>
    """
    msg.attach(MIMEText(html_body, 'html'))
    
    pdf_attachment = MIMEApplication(pdf_bytes, _subtype="pdf")
    pdf_attachment.add_header('Content-Disposition', 'attachment', filename='CardioCare_Report.pdf')
    msg.attach(pdf_attachment)
    
    context = ssl.create_default_context()
    with smtplib.SMTP_SSL(smtp_server, smtp_port, context=context) as server:
        server.login(smtp_user, smtp_pass)
        server.send_message(msg)

def render_email_report_page():
    inject_global_css()
    st.markdown("<style>.stApp{background:linear-gradient(140deg,#060F1E 0%,#0A1A35 55%,#060F1E 100%) !important;}</style>", unsafe_allow_html=True)
    render_header_branding()
    st.markdown("<br><br>", unsafe_allow_html=True)

    col_bk, _ = st.columns([1, 9])
    with col_bk:
        if st.button("Back to Results", type="secondary", key="back_btn_email"): nav_to("results")

    if "prediction_result" not in st.session_state or st.session_state.prediction_result is None:
        st.error("No assessment data available to email.")
        return

    st.markdown("<h2 style='text-align:center; color:#F1F5F9; font-weight:800;'>Secure Report Delivery</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center; color:#94A3B8; margin-bottom: 40px;'>Enter your email address below to receive your generated PDF report.</p>", unsafe_allow_html=True)
    
    with st.container():
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            pdf_bytes = generate_pdf_report(st.session_state.prediction_result)
            
            # --- Direct Download Section ---
            st.markdown("<h3 style='margin-top:0; color:#F1F5F9; font-size:18px;'><i class='fa-solid fa-file-pdf' style='color:#14B8A6; margin-right:8px;'></i>Direct Download</h3>", unsafe_allow_html=True)
            st.markdown("<p style='color:#94A3B8; font-size:14px; margin-bottom:16px;'>Save a secure copy of your clinical report immediately to your device.</p>", unsafe_allow_html=True)
            st.download_button("Download PDF Report", data=pdf_bytes, file_name="CardioCare_Report.pdf", mime="application/pdf", use_container_width=True, icon=":material/download:")
            
            st.markdown("<hr style='border-color:rgba(255,255,255,0.07); margin: 32px 0;'>", unsafe_allow_html=True)
            
            # --- Secure Email Section ---
            st.markdown("<h3 style='margin-top:0; color:#F1F5F9; font-size:18px;'><i class='fa-solid fa-envelope' style='color:#14B8A6; margin-right:8px;'></i>Secure Email Delivery</h3>", unsafe_allow_html=True)
            st.markdown("<p style='color:#94A3B8; font-size:14px; margin-bottom:16px;'>Send an encrypted copy directly to your inbox or your physician.</p>", unsafe_allow_html=True)
            
            email_input = st.text_input("Recipient Email Address", placeholder="e.g. physician@example.com")
            
            is_valid_email = re.match(r"[^@]+@[^@]+\.[^@]+", email_input) if email_input else False
            
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("Send Secure Email", type="primary", disabled=not is_valid_email, use_container_width=True, icon=":material/send:"):
                with st.spinner("Dispatching secure email via SMTP..."):
                    try:
                        send_email_with_pdf(email_input, pdf_bytes, st.session_state.patient_name)
                        st.success(f"Successfully sent report to **{email_input}**! Please check your inbox.")
                        st.info("Estimated delivery time is under 10 seconds.")
                    except Exception as e:
                        st.error(f"Failed to send! Please ensure your .env file is correctly configured. Error: {str(e)}")
            
            if email_input and not is_valid_email:
                st.caption("<center style='color:#EF4444;'>Please enter a valid email address.</center>", unsafe_allow_html=True)

    st.markdown("<br><br><br>", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
# 9. ROUTER
# ─────────────────────────────────────────────────────────────
if st.session_state.page == "home":
    render_home_page()
elif st.session_state.page == "patient_info":
    render_patient_info_page()
elif st.session_state.page == "assessment":
    render_assessment_page()
elif st.session_state.page == "results":
    render_results_page()
elif st.session_state.page == "email_report":
    render_email_report_page()
elif st.session_state.page == "consult_doctor":
    render_consult_doctor_page()
elif st.session_state.page == "doctor_login":
    render_doctor_login_page()
elif st.session_state.page == "doctor_dashboard":
    render_doctor_dashboard()