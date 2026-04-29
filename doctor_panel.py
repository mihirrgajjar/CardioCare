# ─────────────────────────────────────────────────────────────
# DOCTOR PANEL MODULE
# Handles doctor authentication, dashboard, and patient reports
# ─────────────────────────────────────────────────────────────

import streamlit as st
import json
from datetime import datetime
import joblib
import os
from fpdf import FPDF
import pandas as pd
import numpy as np
import plotly.graph_objects as go

# ─────────────────────────────────────────────────────────────
# DEMO DOCTOR ACCOUNTS
# ─────────────────────────────────────────────────────────────
DEMO_DOCTORS = {
    "Dr. Rajesh Kumar": {
        "password": "doctor123",
        "specialization": "Interventional Cardiologist",
        "experience": "15+ years",
        "hospital": "Apollo Hospitals",
        "email": "rajesh.kumar@apollo.com",
        "icon": "RK"
    },
    "Dr. Priya Sharma": {
        "password": "doctor123",
        "specialization": "Cardiac Surgeon",
        "experience": "12+ years",
        "hospital": "Max Healthcare",
        "email": "priya.sharma@max.com",
        "icon": "PS"
    },
    "Dr. Amit Patel": {
        "password": "doctor123",
        "specialization": "Preventive Cardiologist",
        "experience": "18+ years",
        "hospital": "Fortis Healthcare",
        "email": "amit.patel@fortis.com",
        "icon": "AP"
    },
    "Dr. Neha Gupta": {
        "password": "doctor123",
        "specialization": "Echocardiography Specialist",
        "experience": "10+ years",
        "hospital": "Medanta Hospital",
        "email": "neha.gupta@medanta.com",
        "icon": "NG"
    },
    "Dr. Vikram Singh": {
        "password": "doctor123",
        "specialization": "Electrophysiologist",
        "experience": "14+ years",
        "hospital": "BLK Super Specialty",
        "email": "vikram.singh@blk.com",
        "icon": "VS"
    },
    "Dr. Anjali Verma": {
        "password": "doctor123",
        "specialization": "Clinical Cardiologist",
        "experience": "11+ years",
        "hospital": "Manipal Hospitals",
        "email": "anjali.verma@manipal.com",
        "icon": "AV"
    }
}

# ─────────────────────────────────────────────────────────────
# HELPER FUNCTIONS
# ─────────────────────────────────────────────────────────────

def generate_doctor_pdf_report(report):
    """Generate PDF report for doctor panel"""
    res = report['full_report']
    inputs = res["inputs"]
    disease_prob = res["score"]
    patient_name = report['patient_name']
    
    def risk_category(prob):
        if prob <= 0.30:    return "Low Risk", [16, 185, 129]
        elif prob <= 0.60:  return "Moderate Risk", [245, 158, 11]
        elif prob <= 0.80:  return "High Risk", [249, 115, 22]
        else:               return "Critical Risk", [239, 68, 68]
        
    category, color_rgb = risk_category(disease_prob)
    
    pdf = FPDF()
    pdf.add_page()
    
    # Header
    pdf.set_fill_color(10, 37, 64)
    pdf.rect(0, 0, 210, 28, 'F')
    pdf.set_fill_color(20, 184, 166)
    pdf.rect(0, 28, 210, 2, 'F')
    
    if os.path.exists("favicon.png"):
        pdf.image("favicon.png", 10, 6, 16)
        
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(255, 255, 255)
    pdf.set_xy(30, 8)
    pdf.cell(100, 12, "CardioCare", ln=False, align="L")
    
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(200, 200, 200)
    pdf.set_xy(140, 11)
    pdf.cell(60, 10, "Official Clinical Report", ln=False, align="R")
    
    pdf.set_y(40)
    
    # Patient Info
    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(10, 37, 64)
    pdf.cell(0, 10, f"Patient: {patient_name}", ln=True, align="L")
    
    pdf.set_font("Helvetica", "", 12)
    pdf.set_text_color(71, 85, 105)
    pdf.multi_cell(0, 5, "This assessment was generated using a clinically-validated Random Forest machine learning model analyzing specific physiological parameters.")
    pdf.ln(5)
    
    # Risk Result
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(10, 37, 64)
    pdf.cell(0, 8, f"Diagnostic Result: {category} ({disease_prob*100:.1f}%)", ln=True)
    
    y_bar = pdf.get_y() + 2
    pdf.set_fill_color(241, 245, 249)
    pdf.rect(10, y_bar, 190, 8, 'F')
    
    fill_width = 190 * min(disease_prob, 1.0)
    pdf.set_fill_color(color_rgb[0], color_rgb[1], color_rgb[2])
    pdf.rect(10, y_bar, fill_width, 8, 'F')
    
    pdf.set_y(y_bar + 12)
    
    # Parameters Table
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(10, 37, 64)
    pdf.cell(0, 10, "Patient Core Vitals & Parameters", ln=True)
    
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(255, 255, 255)
    pdf.set_fill_color(44, 123, 229)
    pdf.cell(50, 8, "Parameter", border=1, fill=True)
    pdf.cell(50, 8, "Value", border=1, fill=True)
    pdf.cell(90, 8, "Clinical Significance", border=1, fill=True, ln=True)
    
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(71, 85, 105)
    
    params = [
        ("Age", f"{inputs['age']} years", "Patient age in years"),
        ("Sex", "Male" if inputs['sex_enc'] else "Female", "Biological sex"),
        ("Resting BP", f"{inputs['trestbps']} mmHg", "Blood pressure at rest"),
        ("Cholesterol", f"{inputs['chol']} mg/dL", "Total serum cholesterol"),
        ("Max HR", f"{inputs['thalach']} bpm", "Peak heart rate during exercise"),
        ("Oldpeak", f"{inputs['oldpeak']:.1f}", "ST-segment depression"),
    ]
    
    for param, value, significance in params:
        pdf.cell(50, 8, param, border=1)
        pdf.cell(50, 8, str(value), border=1)
        pdf.cell(90, 8, significance, border=1, ln=True)
    
    pdf.ln(10)
    
    # Clinical Recommendation
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(10, 37, 64)
    pdf.cell(0, 8, "Clinical Recommendation", ln=True)
    
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(71, 85, 105)
    
    if disease_prob > 0.80:
        rec = "Immediate cardiology consultation recommended. This profile indicates critical-level risk."
    elif disease_prob > 0.60:
        rec = "High risk detected. Schedule a comprehensive cardiac evaluation including stress testing."
    elif disease_prob > 0.30:
        rec = "Moderate risk. Encourage dietary changes, regular exercise, and follow-up within 3-6 months."
    else:
        rec = "Low risk. Routine annual health checks are sufficient."
    
    pdf.multi_cell(0, 5, rec)
    
    # Footer
    pdf.ln(10)
    pdf.set_font("Helvetica", "", 8)
    pdf.set_text_color(148, 163, 184)
    pdf.cell(0, 5, f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=True, align="C")
    pdf.cell(0, 5, "CardioCare - AI-Powered Cardiac Risk Assessment", ln=True, align="C")
    
    return bytes(pdf.output())

def render_patient_report_view(report):
    """Display patient report in doctor panel (same as results page)"""
    st.markdown(
        '<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css">',
        unsafe_allow_html=True,
    )
    
    st.markdown("""
    <style>
    .cc-header-brand {
        position:fixed; top:0; left:0; width:100vw; z-index:999999;
        background: linear-gradient(140deg, #0A2540 0%, #0F3460 55%, #123A6B 100%);
        height:66px;
        display:flex; justify-content:center; align-items:center;
        box-shadow:0 2px 20px rgba(10,37,64,.25);
    }
    .cc-nav-brand{
        display:flex;align-items:center;gap:11px;
        font-size:20px;font-weight:800;color:white !important;letter-spacing:-.4px;
    }
    .cc-brand-icon{
        width:36px;height:36px;background: linear-gradient(135deg, #2C7BE5 0%, #14B8A6 100%);border-radius:9px;
        display:flex;align-items:center;justify-content:center;
        font-size:16px;color:white !important;flex-shrink:0;
    }
    .stApp {
        padding-top: 20px !important;
        background: linear-gradient(140deg, #060F1E 0%, #0A1A35 55%, #060F1E 100%) !important;
        background-attachment: fixed !important;
        min-height: 100vh !important;
    }
    h1,h2,h3,h4{color:#F1F5F9 !important;}
    p,li{color:#94A3B8 !important;}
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
    .cc-table { width: 100%; border-collapse: collapse; margin-bottom: 10px; font-size: 13.5px; }
    .cc-table th { text-align: left; color: #14B8A6 !important; font-weight: 700; text-transform: uppercase; letter-spacing: 1px; padding: 12px 15px; border-bottom: 2px solid rgba(255,255,255,0.08); }
    .cc-table td { padding: 11px 15px; color: #CBD5E1 !important; border-bottom: 1px solid rgba(255,255,255,0.05); }
    .cc-table tr:last-child td { border-bottom: none; }
    .cc-table tr:hover { background: rgba(255,255,255,0.02); }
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
    <div class="cc-header-brand">
        <div class="cc-nav-brand">
            <div class="cc-brand-icon"><i class="fa-solid fa-heart-pulse"></i></div>
            CardioCare
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<br><br>", unsafe_allow_html=True)
    
    # Back button
    col_bk, _ = st.columns([1.8, 8.2])
    with col_bk:
        if st.button("← Back to Dashboard", type="secondary"):
            st.session_state.show_patient_report = False
            st.session_state.viewing_patient_report = None
            st.rerun()
    
    res = report['full_report']
    disease_prob = res["score"]
    inputs = res["inputs"]
    
    def risk_category(prob):
        if prob <= 0.30:    return "Low Risk", "low", "#34D399"
        elif prob <= 0.60:  return "Moderate Risk", "moderate", "#FCD34D"
        elif prob <= 0.80:  return "High Risk", "high", "#FB923C"
        else:               return "Critical Risk", "critical", "#F87171"
    
    category, css_cls, color_hex = risk_category(disease_prob)
    
    st.markdown('<span class="asmnt-lbl">Patient Report - ' + report['patient_name'] + '</span>', unsafe_allow_html=True)
    
    rc, ic = st.columns([1.3, 1], gap="large")
    with rc:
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
        st.markdown("<strong style='color:#F1F5F9; font-size:16px;'>Clinical Recommendation</strong>", unsafe_allow_html=True)
        if disease_prob > 0.80:
            st.error("**Immediate cardiology consultation recommended.**\n\nThis profile indicates critical-level risk.")
        elif disease_prob > 0.60:
            st.warning("**High risk detected — evaluation advised.**\n\nSchedule a comprehensive cardiac evaluation.")
        elif disease_prob > 0.30:
            st.info("**Moderate risk — proactive monitoring recommended.**\n\nEncourage lifestyle modifications and follow-up.")
        else:
            st.success("**Low risk — continue healthy habits.**\n\nRoutine annual health checks are sufficient.")
        
        st.markdown("<br><strong style='color:#F1F5F9; font-size:16px;'>Key Parameters</strong>", unsafe_allow_html=True)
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
    
    st.markdown("<br><hr style='border-color:rgba(255,255,255,.07);margin:20px 0;'>", unsafe_allow_html=True)
    st.markdown('<span class="asmnt-lbl">Risk Breakdown</span>', unsafe_allow_html=True)
    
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
                    patient_values.append(0.0)
            else:
                patient_values.append(0.0)
        
        # Scale the patient values
        patient_array = np.array(patient_values).reshape(1, -1)
        try:
            patient_scaled = scaler.transform(patient_array)[0]
            
            # Calculate contribution
            base_importances = model.feature_importances_
            contributions = base_importances * np.abs(patient_scaled)
            
            # Normalize contributions
            total_contribution = np.sum(contributions)
            if total_contribution > 0:
                normalized_contributions = contributions / total_contribution
            else:
                normalized_contributions = base_importances / np.sum(base_importances)
            
            # Create dataframe
            contrib_df = pd.DataFrame({
                "Feature": feature_names,
                "Contribution": normalized_contributions
            })
            
            # Sort and take top 8
            contrib_df = contrib_df.sort_values(by="Contribution", ascending=True).tail(8)
            
            # Translate names
            name_map = {"age": "Age", "sex": "Sex", "cp": "Chest Pain Type", "trestbps": "Resting BP", "chol": "Cholesterol", 
                        "fbs": "Fasting Blood Sugar", "restecg": "Resting ECG", "thalach": "Max Heart Rate", "exang": "Exercise Angina",
                        "oldpeak": "ST Depression", "slope": "ST Slope", "ca": "Major Vessels", "thal": "Thalassemia"}
            contrib_df["Feature"] = contrib_df["Feature"].map(lambda x: name_map.get(x, x))
            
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
            # Fallback to basic feature importances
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
    
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("← Back to Dashboard", type="secondary", use_container_width=True):
        st.session_state.show_patient_report = False
        st.session_state.viewing_patient_report = None
        st.rerun()

# ─────────────────────────────────────────────────────────────
# DOCTOR LOGIN PAGE
# ─────────────────────────────────────────────────────────────
def render_doctor_login_page():
    """Render doctor login interface"""
    
    # Inject navbar CSS and Font Awesome
    st.markdown(
        '<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css">',
        unsafe_allow_html=True,
    )
    
    st.markdown("""
    <style>
    .cc-header-brand {
        position:fixed; top:0; left:0; width:100vw; z-index:999999;
        background: linear-gradient(140deg, #0A2540 0%, #0F3460 55%, #123A6B 100%);
        height:66px;
        display:flex; justify-content:center; align-items:center;
        box-shadow:0 2px 20px rgba(10,37,64,.25);
    }
    .cc-nav-brand{
        display:flex;align-items:center;gap:11px;
        font-size:20px;font-weight:800;color:white !important;letter-spacing:-.4px;
    }
    .cc-brand-icon{
        width:36px;height:36px;background: linear-gradient(135deg, #2C7BE5 0%, #14B8A6 100%);border-radius:9px;
        display:flex;align-items:center;justify-content:center;
        font-size:16px;color:white !important;flex-shrink:0;
    }
    </style>
    <div class="cc-header-brand">
        <div class="cc-nav-brand">
            <div class="cc-brand-icon"><i class="fa-solid fa-heart-pulse"></i></div>
            CardioCare
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <style>
    .stApp {
        padding-top: 20px !important;
        background: linear-gradient(140deg, #060F1E 0%, #0A1A35 55%, #060F1E 100%) !important;
        background-attachment: fixed !important;
        min-height: 100vh !important;
    }
    .doctor-login-container {
        max-width: 500px;
        margin: 60px auto;
        background: linear-gradient(135deg, rgba(44, 123, 229, 0.1) 0%, rgba(20, 184, 166, 0.05) 100%);
        border: 2px solid rgba(20, 184, 166, 0.3);
        border-radius: 24px;
        padding: 60px 45px;
        box-shadow: 0 20px 60px rgba(20, 184, 166, 0.2), inset 0 1px 0 rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(10px);
        position: relative;
        overflow: hidden;
    }
    .doctor-login-container::before {
        content: '';
        position: absolute;
        top: -50%;
        right: -50%;
        width: 300px;
        height: 300px;
        background: radial-gradient(circle, rgba(44, 123, 229, 0.15) 0%, transparent 70%);
        border-radius: 50%;
        pointer-events: none;
    }
    .doctor-login-container::after {
        content: '';
        position: absolute;
        bottom: -30%;
        left: -30%;
        width: 250px;
        height: 250px;
        background: radial-gradient(circle, rgba(20, 184, 166, 0.1) 0%, transparent 70%);
        border-radius: 50%;
        pointer-events: none;
    }
    .doctor-login-icon {
        width: 70px;
        height: 70px;
        background: linear-gradient(135deg, #2C7BE5 0%, #14B8A6 100%);
        border-radius: 16px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 32px;
        color: white;
        margin: 0 auto 24px;
        box-shadow: 0 12px 32px rgba(20, 184, 166, 0.3);
    }
    .doctor-login-title {
        font-size: 32px;
        font-weight: 900;
        color: #F1F5F9 !important;
        text-align: center;
        margin-bottom: 8px;
        letter-spacing: -0.5px;
        position: relative;
        z-index: 1;
    }
    .doctor-login-subtitle {
        font-size: 14px;
        color: #94A3B8 !important;
        text-align: center;
        margin-bottom: 40px;
        position: relative;
        z-index: 1;
        line-height: 1.6;
    }
    .doctor-login-label {
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1.2px;
        text-transform: uppercase;
        color: #CBD5E1 !important;
        margin-bottom: 10px;
        display: block;
        position: relative;
        z-index: 1;
    }
    .doctor-login-input {
        background: rgba(255, 255, 255, 0.05) !important;
        border: 1.5px solid rgba(44, 123, 229, 0.35) !important;
        border-radius: 14px !important;
        color: #F1F5F9 !important;
        padding: 14px 18px !important;
        margin-bottom: 24px !important;
        font-size: 14px !important;
        transition: all 0.3s ease !important;
        position: relative;
        z-index: 1;
    }
    .doctor-login-input:focus {
        border-color: #14B8A6 !important;
        box-shadow: 0 0 0 2px rgba(20, 184, 166, 0.2) !important;
        background: rgba(255, 255, 255, 0.08) !important;
    }
    .doctor-login-btn {
        background: linear-gradient(135deg, #2C7BE5 0%, #14B8A6 100%) !important;
        color: white !important;
        font-weight: 800 !important;
        border: none !important;
        border-radius: 14px !important;
        padding: 16px 32px !important;
        width: 100% !important;
        box-shadow: 0 8px 24px rgba(44, 123, 229, 0.4) !important;
        transition: all 0.3s ease !important;
        font-size: 14px !important;
        text-transform: uppercase !important;
        letter-spacing: 1.2px !important;
        position: relative;
        z-index: 1;
        cursor: pointer;
    }
    .doctor-login-btn:hover {
        transform: translateY(-4px) !important;
        box-shadow: 0 12px 32px rgba(44, 123, 229, 0.55) !important;
    }
    .doctor-login-btn:active {
        transform: translateY(-2px) !important;
    }
    .doctor-login-error {
        background: rgba(239, 68, 68, 0.1) !important;
        border: 1px solid rgba(239, 68, 68, 0.3) !important;
        border-radius: 12px !important;
        padding: 14px 16px !important;
        color: #F87171 !important;
        font-size: 13px !important;
        margin-bottom: 20px !important;
        position: relative;
        z-index: 1;
    }
    .doctor-login-success {
        background: rgba(16, 185, 129, 0.1) !important;
        border: 1px solid rgba(16, 185, 129, 0.3) !important;
        border-radius: 12px !important;
        padding: 14px 16px !important;
        color: #34D399 !important;
        font-size: 13px !important;
        margin-bottom: 20px !important;
        position: relative;
        z-index: 1;
    }
    .doctor-back-link {
        text-align: center;
        margin-top: 32px;
        position: relative;
        z-index: 1;
    }
    .doctor-back-link a {
        color: #14B8A6 !important;
        text-decoration: none;
        font-size: 13px;
        font-weight: 600;
        transition: all 0.3s ease;
        display: inline-flex;
        align-items: center;
        gap: 6px;
    }
    .doctor-back-link a:hover {
        color: #0EA293 !important;
        transform: translateX(-4px);
    }
    </style>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="doctor-login-container">
        <div class="doctor-login-icon"><i class="fa-solid fa-stethoscope"></i></div>
        <div class="doctor-login-title">Doctor Portal</div>
        <div class="doctor-login-subtitle">Secure access to patient assessments and clinical reports</div>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown('<label class="doctor-login-label">Select Doctor</label>', unsafe_allow_html=True)
        selected_doctor = st.selectbox(
            "Doctor",
            list(DEMO_DOCTORS.keys()),
            label_visibility="collapsed",
            key="doctor_select"
        )
        
        st.markdown('<label class="doctor-login-label">Password</label>', unsafe_allow_html=True)
        password = st.text_input(
            "Password",
            type="password",
            label_visibility="collapsed",
            key="doctor_password"
        )
        
        if st.button("Login to Dashboard", key="doctor_login_btn", use_container_width=True):
            if password == DEMO_DOCTORS[selected_doctor]["password"]:
                st.session_state.doctor_logged_in = True
                st.session_state.current_doctor = selected_doctor
                st.session_state.page = "doctor_dashboard"
                st.rerun()
            else:
                st.markdown(
                    '<div class="doctor-login-error">❌ Invalid password. Please try again.</div>',
                    unsafe_allow_html=True
                )
        
        st.markdown("""
        <div class="doctor-back-link">
            <a href="?nav=home">← Back to Home</a>
        </div>
        """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
# DOCTOR DASHBOARD PAGE
# ─────────────────────────────────────────────────────────────
def render_doctor_dashboard():
    """Render doctor dashboard with patient reports"""
    
    # Initialize session state for report viewing
    if "show_patient_report" not in st.session_state:
        st.session_state.show_patient_report = False
    if "viewing_patient_report" not in st.session_state:
        st.session_state.viewing_patient_report = None
    
    # If viewing a report, display it
    if st.session_state.show_patient_report and st.session_state.viewing_patient_report:
        render_patient_report_view(st.session_state.viewing_patient_report)
        return
    
    # Inject navbar CSS and Font Awesome
    st.markdown(
        '<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css">',
        unsafe_allow_html=True,
    )
    
    st.markdown("""
    <style>
    .cc-header-brand {
        position:fixed; top:0; left:0; width:100vw; z-index:999999;
        background: linear-gradient(140deg, #0A2540 0%, #0F3460 55%, #123A6B 100%);
        height:66px;
        display:flex; justify-content:center; align-items:center;
        box-shadow:0 2px 20px rgba(10,37,64,.25);
    }
    .cc-nav-brand{
        display:flex;align-items:center;gap:11px;
        font-size:20px;font-weight:800;color:white !important;letter-spacing:-.4px;
    }
    .cc-brand-icon{
        width:36px;height:36px;background: linear-gradient(135deg, #2C7BE5 0%, #14B8A6 100%);border-radius:9px;
        display:flex;align-items:center;justify-content:center;
        font-size:16px;color:white !important;flex-shrink:0;
    }
    </style>
    <div class="cc-header-brand">
        <div class="cc-nav-brand">
            <div class="cc-brand-icon"><i class="fa-solid fa-heart-pulse"></i></div>
            CardioCare
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <style>
    .stApp {
        padding-top: 20px !important;
        background: linear-gradient(140deg, #060F1E 0%, #0A1A35 55%, #060F1E 100%) !important;
        background-attachment: fixed !important;
        min-height: 100vh !important;
    }
    .doctor-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 30px 0;
        border-bottom: 1px solid rgba(255, 255, 255, 0.07);
        margin-bottom: 40px;
    }
    .doctor-profile-card {
        background: linear-gradient(135deg, rgba(44, 123, 229, 0.1) 0%, rgba(20, 184, 166, 0.1) 100%);
        border: 1px solid rgba(20, 184, 166, 0.3);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 30px;
    }
    .doctor-avatar-circle {
        width: 80px;
        height: 80px;
        background: linear-gradient(135deg, #2C7BE5 0%, #14B8A6 100%);
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 32px;
        font-weight: 800;
        color: white;
        margin-bottom: 16px;
        box-shadow: 0 8px 24px rgba(20, 184, 166, 0.3);
    }
    .doctor-name-title {
        font-size: 24px;
        font-weight: 900;
        color: #F1F5F9 !important;
        letter-spacing: -0.5px;
        margin-bottom: 4px;
    }
    .doctor-spec-text {
        font-size: 13px;
        color: #14B8A6 !important;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 16px;
    }
    .doctor-info-grid {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 16px;
        margin-top: 16px;
    }
    .doctor-info-item {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.07);
        border-radius: 12px;
        padding: 12px 16px;
        font-size: 12px;
        color: #94A3B8 !important;
    }
    .doctor-info-item strong {
        color: #F1F5F9 !important;
        display: block;
        font-size: 13px;
        margin-bottom: 4px;
    }
    .logout-btn {
        background: rgba(239, 68, 68, 0.1) !important;
        border: 1px solid rgba(239, 68, 68, 0.3) !important;
        color: #F87171 !important;
        border-radius: 8px !important;
        padding: 8px 16px !important;
        font-size: 12px !important;
        font-weight: 600 !important;
        cursor: pointer !important;
    }
    .logout-btn:hover {
        background: rgba(239, 68, 68, 0.2) !important;
    }
    .reports-title {
        font-size: 20px;
        font-weight: 800;
        color: #F1F5F9 !important;
        margin-bottom: 24px;
        display: flex;
        align-items: center;
        gap: 12px;
    }
    .reports-title-icon {
        width: 32px;
        height: 32px;
        background: linear-gradient(135deg, #2C7BE5 0%, #14B8A6 100%);
        border-radius: 8px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 16px;
    }
    .patient-card {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.07);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 16px;
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }
    .patient-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: linear-gradient(90deg, #2C7BE5 0%, #14B8A6 100%);
    }
    .patient-card:hover {
        border-color: rgba(20, 184, 166, 0.3);
        box-shadow: 0 12px 32px rgba(20, 184, 166, 0.15);
        transform: translateY(-4px);
    }
    .patient-header {
        display: flex;
        justify-content: space-between;
        align-items: start;
        margin-bottom: 16px;
    }
    .patient-name-card {
        font-size: 18px;
        font-weight: 800;
        color: #F1F5F9 !important;
    }
    .risk-badge-card {
        display: inline-block;
        padding: 6px 14px;
        border-radius: 999px;
        font-size: 11px;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.8px;
        border: 1px solid;
    }
    .risk-low-card {
        background: rgba(16, 185, 129, 0.14);
        color: #34D399 !important;
        border-color: rgba(16, 185, 129, 0.32);
    }
    .risk-moderate-card {
        background: rgba(245, 158, 11, 0.14);
        color: #FCD34D !important;
        border-color: rgba(245, 158, 11, 0.32);
    }
    .risk-high-card {
        background: rgba(249, 115, 22, 0.14);
        color: #FB923C !important;
        border-color: rgba(249, 115, 22, 0.32);
    }
    .risk-critical-card {
        background: rgba(239, 68, 68, 0.14);
        color: #F87171 !important;
        border-color: rgba(239, 68, 68, 0.32);
    }
    .patient-meta-card {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 12px;
        margin-bottom: 16px;
    }
    .meta-item-card {
        background: rgba(255, 255, 255, 0.02);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 8px;
        padding: 10px 12px;
        font-size: 12px;
        color: #94A3B8 !important;
    }
    .meta-item-card strong {
        color: #CBD5E1 !important;
        display: block;
        font-size: 13px;
        margin-bottom: 2px;
    }
    .patient-score-card {
        font-size: 36px;
        font-weight: 900;
        color: #F1F5F9 !important;
        margin-bottom: 4px;
    }
    .patient-score-label {
        font-size: 12px;
        color: #94A3B8 !important;
    }
    .patient-actions-card {
        display: flex;
        gap: 12px;
        margin-top: 16px;
    }
    .action-btn-card {
        flex: 1;
        padding: 10px 16px;
        border-radius: 8px;
        border: none;
        font-size: 12px;
        font-weight: 700;
        cursor: pointer;
        transition: all 0.2s ease;
        text-transform: uppercase;
        letter-spacing: 0.8px;
    }
    .btn-view-card {
        background: linear-gradient(135deg, #2C7BE5 0%, #14B8A6 100%);
        color: white !important;
    }
    .btn-view-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(44, 123, 229, 0.3);
    }
    .btn-download-card {
        background: rgba(20, 184, 166, 0.1);
        color: #14B8A6 !important;
        border: 1px solid rgba(20, 184, 166, 0.3);
    }
    .btn-download-card:hover {
        background: rgba(20, 184, 166, 0.2);
    }
    .no-reports-card {
        text-align: center;
        padding: 80px 20px;
        color: #94A3B8 !important;
    }
    .no-reports-text {
        font-size: 16px;
        margin-bottom: 8px;
    }
    .no-reports-subtext {
        font-size: 13px;
        color: #64748B !important;
    }
    </style>
    """, unsafe_allow_html=True)
    
    if "doctor_logged_in" not in st.session_state or not st.session_state.doctor_logged_in:
        st.error("Please log in first")
        return
    
    doctor_name = st.session_state.current_doctor
    doctor_info = DEMO_DOCTORS[doctor_name]
    
    # Doctor Profile Card
    st.markdown(f"""
    <div class="doctor-profile-card">
        <div style="display: flex; justify-content: space-between; align-items: start;">
            <div>
                <div class="doctor-avatar-circle">{doctor_info['icon']}</div>
                <div class="doctor-name-title">{doctor_name}</div>
                <div class="doctor-spec-text">{doctor_info['specialization']}</div>
                <div class="doctor-info-grid">
                    <div class="doctor-info-item">
                        <strong>Experience</strong>
                        {doctor_info['experience']}
                    </div>
                    <div class="doctor-info-item">
                        <strong>Hospital</strong>
                        {doctor_info['hospital']}
                    </div>
                    <div class="doctor-info-item">
                        <strong>Email</strong>
                        {doctor_info['email']}
                    </div>
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Logout button at top right
    col_spacer, col_logout = st.columns([15, 1])
    with col_logout:
        if st.button("Logout", key="doctor_logout", use_container_width=True):
            st.session_state.doctor_logged_in = False
            st.session_state.current_doctor = None
            st.session_state.page = "home"
            st.rerun()
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Patient Reports Section
    st.markdown("""
    <div class="reports-title">
        <div class="reports-title-icon">
            <i class="fa-solid fa-file-medical"></i>
        </div>
        Patient Reports
    </div>
    """, unsafe_allow_html=True)
    
    # Get patient reports from session state
    if "patient_reports" not in st.session_state:
        st.session_state.patient_reports = []
    
    if len(st.session_state.patient_reports) == 0:
        st.markdown("""
        <div class="no-reports-card">
            <div style="font-size: 48px; margin-bottom: 16px;">-</div>
            <div class="no-reports-text">No patient reports yet</div>
            <div class="no-reports-subtext">Patient reports will appear here when consultations are booked</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        for idx, report in enumerate(st.session_state.patient_reports):
            risk_class = get_risk_class(report['risk_score'])
            risk_label = get_risk_label(report['risk_score'])
            
            st.markdown(f"""
            <div class="patient-card">
                <div class="patient-header">
                    <div class="patient-name-card">{report['patient_name']}</div>
                    <span class="risk-badge-card risk-{risk_class}-card">{risk_label}</span>
                </div>
                <div class="patient-meta-card">
                    <div class="meta-item-card">
                        <strong>Appointment</strong>
                        {report['appointment_time']}
                    </div>
                    <div class="meta-item-card">
                        <strong>Age</strong>
                        {report['age']} years
                    </div>
                    <div class="meta-item-card">
                        <strong>Sex</strong>
                        {report['sex']}
                    </div>
                    <div class="meta-item-card">
                        <strong>Risk Score</strong>
                        {report['risk_score']*100:.1f}%
                    </div>
                </div>
                <div class="patient-score-card">{report['risk_score']*100:.1f}%</div>
                <div class="patient-score-label">Cardiac Disease Probability</div>
            </div>
            """, unsafe_allow_html=True)
            
            col_view, col_download = st.columns(2)
            with col_view:
                if st.button(f"View Report", key=f"view_report_{idx}", use_container_width=True):
                    st.session_state.viewing_patient_report = report
                    st.session_state.show_patient_report = True
                    st.rerun()
            
            with col_download:
                # Generate PDF and provide download
                pdf_bytes = generate_doctor_pdf_report(report)
                st.download_button(
                    label="Download PDF",
                    data=pdf_bytes,
                    file_name=f"{report['patient_name'].replace(' ', '_')}_report.pdf",
                    mime="application/pdf",
                    key=f"pdf_download_{idx}",
                    use_container_width=True
                )


def get_risk_class(score):
    """Get CSS risk class based on score"""
    if score <= 0.30:
        return "low"
    elif score <= 0.60:
        return "moderate"
    elif score <= 0.80:
        return "high"
    else:
        return "critical"


def get_risk_label(score):
    """Get risk label based on score"""
    if score <= 0.30:
        return "Low Risk"
    elif score <= 0.60:
        return "Moderate Risk"
    elif score <= 0.80:
        return "High Risk"
    else:
        return "Critical Risk"
