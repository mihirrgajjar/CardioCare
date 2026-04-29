# ─────────────────────────────────────────────────────────────
# CONSULT DOCTOR PAGE
# Handles doctor selection and appointment booking
# ─────────────────────────────────────────────────────────────

import streamlit as st
from datetime import datetime, timedelta
from doctor_panel import DEMO_DOCTORS, get_risk_class, get_risk_label

# ─────────────────────────────────────────────────────────────
# CONSULT DOCTOR PAGE
# ─────────────────────────────────────────────────────────────
def render_consult_doctor_page():
    """Render doctor selection and appointment booking page"""
    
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
    }
    .consult-header {
        text-align: center;
        margin-bottom: 30px;
        padding-top: 0px;
    }
    .consult-header-icon {
        width: 80px;
        height: 80px;
        background: linear-gradient(135deg, #2C7BE5 0%, #14B8A6 100%);
        border-radius: 20px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 40px;
        margin: 0 auto 20px;
        box-shadow: 0 12px 32px rgba(20, 184, 166, 0.3);
    }
    .consult-title {
        font-size: 36px;
        font-weight: 900;
        color: #F1F5F9 !important;
        letter-spacing: -0.5px;
        margin-bottom: 12px;
    }
    .consult-subtitle {
        font-size: 15px;
        color: #94A3B8 !important;
        max-width: 700px;
        margin: 0 auto;
        line-height: 1.6;
    }
    .doctors-section-title {
        font-size: 18px;
        font-weight: 800;
        color: #F1F5F9 !important;
        margin-bottom: 24px;
        display: flex;
        align-items: center;
        gap: 12px;
    }
    .doctors-section-icon {
        width: 32px;
        height: 32px;
        background: linear-gradient(135deg, #2C7BE5 0%, #14B8A6 100%);
        border-radius: 8px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 16px;
    }
    .doctor-card {
        background: rgba(255, 255, 255, 0.03);
        border: 2px solid rgba(255, 255, 255, 0.07);
        border-radius: 16px;
        padding: 16px;
        margin-bottom: 16px;
        cursor: pointer;
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }
    .doctor-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: linear-gradient(90deg, #2C7BE5 0%, #14B8A6 100%);
        opacity: 0;
        transition: opacity 0.3s ease;
    }
    .doctor-card:hover {
        border-color: rgba(20, 184, 166, 0.3);
        box-shadow: 0 12px 32px rgba(20, 184, 166, 0.15);
        transform: translateY(-6px);
    }
    .doctor-card:hover::before {
        opacity: 1;
    }
    .doctor-card.selected {
        border-color: rgba(20, 184, 166, 0.5);
        background: rgba(20, 184, 166, 0.1);
        box-shadow: 0 12px 32px rgba(20, 184, 166, 0.25);
    }
    .doctor-card.selected::before {
        opacity: 1;
    }
    .doctor-card-header {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 12px;
    }
    .doctor-avatar-box {
        width: 50px;
        height: 50px;
        background: linear-gradient(135deg, #2C7BE5 0%, #14B8A6 100%);
        border-radius: 14px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 24px;
        font-weight: 800;
        color: white;
        flex-shrink: 0;
        box-shadow: 0 8px 20px rgba(20, 184, 166, 0.2);
    }
    .doctor-name {
        font-size: 14px;
        font-weight: 800;
        color: #F1F5F9 !important;
        margin-bottom: 2px;
    }
    .doctor-spec {
        font-size: 12px;
        color: #14B8A6 !important;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.8px;
    }
    .doctor-details {
        font-size: 11px;
        color: #94A3B8 !important;
        line-height: 1.5;
        margin-bottom: 12px;
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 8px;
    }
    .doctor-detail-item {
        background: rgba(255, 255, 255, 0.02);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 8px;
        padding: 6px 8px;
    }
    .doctor-detail-item strong {
        color: #CBD5E1 !important;
        display: block;
        font-size: 11px;
        margin-bottom: 2px;
    }
    .doctor-select-btn {
        background: linear-gradient(135deg, #2C7BE5 0%, #14B8A6 100%);
        color: white !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 10px 16px !important;
        font-size: 12px !important;
        font-weight: 700 !important;
        cursor: pointer !important;
        transition: all 0.2s ease !important;
        width: 100% !important;
        text-transform: uppercase !important;
        letter-spacing: 0.8px !important;
    }
    .doctor-select-btn:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(44, 123, 229, 0.3);
    }
    .appointment-section {
        background: linear-gradient(135deg, rgba(44, 123, 229, 0.1) 0%, rgba(20, 184, 166, 0.1) 100%);
        border: 1px solid rgba(20, 184, 166, 0.3);
        border-radius: 16px;
        padding: 32px;
        margin-top: 40px;
    }
    .appointment-title {
        font-size: 20px;
        font-weight: 800;
        color: #F1F5F9 !important;
        margin-bottom: 24px;
        display: flex;
        align-items: center;
        gap: 12px;
    }
    .appointment-title-icon {
        width: 32px;
        height: 32px;
        background: linear-gradient(135deg, #2C7BE5 0%, #14B8A6 100%);
        border-radius: 8px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 16px;
    }
    .appointment-label {
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1.2px;
        text-transform: uppercase;
        color: #CBD5E1 !important;
        margin-bottom: 8px;
        display: block;
    }
    .appointment-input {
        background: rgba(255, 255, 255, 0.05) !important;
        border: 1.5px solid rgba(44, 123, 229, 0.35) !important;
        border-radius: 12px !important;
        color: #F1F5F9 !important;
        padding: 12px 16px !important;
        margin-bottom: 20px !important;
        font-size: 14px !important;
    }
    .appointment-input:focus {
        border-color: #14B8A6 !important;
        box-shadow: 0 0 0 1px #14B8A6 !important;
    }
    .appointment-btn {
        background: linear-gradient(135deg, #14B8A6 0%, #0EA293 100%);
        color: white !important;
        border: none !important;
        border-radius: 30px !important;
        padding: 14px 32px !important;
        font-size: 14px !important;
        font-weight: 800 !important;
        cursor: pointer !important;
        width: 100% !important;
        box-shadow: 0 6px 20px rgba(20, 184, 166, 0.4) !important;
        transition: all 0.25s ease !important;
        text-transform: uppercase !important;
        letter-spacing: 1px !important;
    }
    .appointment-btn:hover {
        transform: translateY(-3px);
        box-shadow: 0 10px 28px rgba(20, 184, 166, 0.55) !important;
    }
    .appointment-btn:disabled {
        opacity: 0.5;
        cursor: not-allowed;
    }
    .success-animation {
        animation: successPulse 0.6s ease-out;
    }
    @keyframes successPulse {
        0% {
            transform: scale(0.8);
            opacity: 0;
        }
        50% {
            transform: scale(1.05);
        }
        100% {
            transform: scale(1);
            opacity: 1;
        }
    }
    .success-message {
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.15) 0%, rgba(20, 184, 166, 0.1) 100%);
        border: 1px solid rgba(16, 185, 129, 0.3);
        border-radius: 16px;
        padding: 32px;
        text-align: center;
        color: #34D399 !important;
        margin-bottom: 24px;
        animation: successPulse 0.6s ease-out;
    }
    .success-icon {
        font-size: 56px;
        margin-bottom: 16px;
    }
    .success-title {
        font-size: 22px;
        font-weight: 800;
        color: #34D399 !important;
        margin-bottom: 12px;
    }
    .success-text {
        font-size: 14px;
        color: #34D399 !important;
        margin-bottom: 6px;
    }
    .success-buttons {
        display: flex;
        gap: 12px;
        margin-top: 24px;
    }
    .success-btn {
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
    .success-btn-primary {
        background: linear-gradient(135deg, #2C7BE5 0%, #14B8A6 100%);
        color: white !important;
    }
    .success-btn-primary:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(44, 123, 229, 0.3);
    }
    .success-btn-secondary {
        background: rgba(255, 255, 255, 0.07);
        color: rgba(255, 255, 255, 0.80) !important;
        border: 1px solid rgba(255, 255, 255, 0.14);
    }
    .success-btn-secondary:hover {
        background: rgba(255, 255, 255, 0.13);
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Initialize session state
    if "selected_doctor" not in st.session_state:
        st.session_state.selected_doctor = None
    if "appointment_booked" not in st.session_state:
        st.session_state.appointment_booked = False
    if "booked_appointment" not in st.session_state:
        st.session_state.booked_appointment = None
    
    # Back button
    col_back, _ = st.columns([1.8, 8.2])
    with col_back:
        if st.button("← Back to Results", type="secondary"):
            st.session_state.page = "results"
            st.rerun()
    
    # Header with Logo
    st.markdown("""
    <div class="consult-header">
        <div class="consult-title">Consult a Cardiologist</div>
        <div class="consult-subtitle">
            Select a qualified cardiologist and book an appointment to discuss your assessment results
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Success Message
    if st.session_state.appointment_booked and st.session_state.booked_appointment:
        appointment = st.session_state.booked_appointment
        st.markdown(f"""
        <div class="success-message">
            <div class="success-icon">✓</div>
            <div class="success-title">Appointment Successfully Booked</div>
            <div class="success-text"><strong>Date:</strong> {appointment['appointment_time']}</div>
            <div class="success-text"><strong>Doctor:</strong> {appointment['doctor_name']}</div>
            <div class="success-text" style="margin-top: 12px; font-size: 12px;">Your report has been sent to the doctor's dashboard</div>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns([1, 1])
        with col1:
            if st.button("Back to Results", key="back_to_results", use_container_width=True):
                st.session_state.appointment_booked = False
                st.session_state.booked_appointment = None
                st.session_state.page = "results"
                st.rerun()
        with col2:
            if st.button("Go to Home", key="go_to_home", use_container_width=True):
                st.session_state.appointment_booked = False
                st.session_state.booked_appointment = None
                st.session_state.page = "home"
                st.rerun()
        return
    
    # Doctor Selection Grid
    st.markdown("""
    <div class="doctors-section-title">
        Select a Doctor
    </div>
    """, unsafe_allow_html=True)
    
    cols = st.columns(3)
    doctor_list = list(DEMO_DOCTORS.items())
    
    for idx, (doctor_name, doctor_info) in enumerate(doctor_list):
        col = cols[idx % 3]
        with col:
            is_selected = st.session_state.selected_doctor == doctor_name
            selected_class = "doctor-card selected" if is_selected else "doctor-card"
            
            st.markdown(f"""
            <div class="{selected_class}">
                <div class="doctor-card-header">
                    <div class="doctor-avatar-box">{doctor_info['icon']}</div>
                    <div>
                        <div class="doctor-name">{doctor_name}</div>
                        <div class="doctor-spec">{doctor_info['specialization']}</div>
                    </div>
                </div>
                <div class="doctor-details">
                    <div class="doctor-detail-item">
                        <strong>Experience</strong>
                        {doctor_info['experience']}
                    </div>
                    <div class="doctor-detail-item">
                        <strong>Hospital</strong>
                        {doctor_info['hospital']}
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            if st.button(
                f"Select {doctor_name.split()[1]}",
                key=f"select_doctor_{idx}",
                use_container_width=True
            ):
                st.session_state.selected_doctor = doctor_name
                st.rerun()
    
    # Appointment Booking Section
    if st.session_state.selected_doctor:
        st.markdown("""
        <style>
        .appointment-section {
            background: linear-gradient(135deg, rgba(44, 123, 229, 0.1) 0%, rgba(20, 184, 166, 0.1) 100%);
            border: 1px solid rgba(20, 184, 166, 0.3);
            border-radius: 16px;
            padding: 32px;
            margin-top: 40px;
        }
        .appointment-title {
            font-size: 20px;
            font-weight: 800;
            color: #F1F5F9 !important;
            margin-bottom: 24px;
            display: flex;
            align-items: center;
            gap: 12px;
        }
        .appointment-title-icon {
            width: 32px;
            height: 32px;
            background: linear-gradient(135deg, #2C7BE5 0%, #14B8A6 100%);
            border-radius: 8px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 16px;
        }
        .appointment-label {
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 1.2px;
            text-transform: uppercase;
            color: #CBD5E1 !important;
            margin-bottom: 8px;
            display: block;
        }
        .appointment-input {
            background: rgba(255, 255, 255, 0.05) !important;
            border: 1.5px solid rgba(44, 123, 229, 0.35) !important;
            border-radius: 12px !important;
            color: #F1F5F9 !important;
            padding: 12px 16px !important;
            margin-bottom: 20px !important;
            font-size: 14px !important;
        }
        .appointment-input:focus {
            border-color: #14B8A6 !important;
            box-shadow: 0 0 0 1px #14B8A6 !important;
        }
        .appointment-btn {
            background: linear-gradient(135deg, #14B8A6 0%, #0EA293 100%);
            color: white !important;
            border: none !important;
            border-radius: 30px !important;
            padding: 14px 32px !important;
            font-size: 14px !important;
            font-weight: 800 !important;
            cursor: pointer !important;
            width: 100% !important;
            box-shadow: 0 6px 20px rgba(20, 184, 166, 0.4) !important;
            transition: all 0.25s ease !important;
            text-transform: uppercase !important;
            letter-spacing: 1px !important;
        }
        .appointment-btn:hover {
            transform: translateY(-3px);
            box-shadow: 0 10px 28px rgba(20, 184, 166, 0.55) !important;
        }
        .appointment-btn:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }
        .appointment-btn-secondary {
            background: rgba(255, 255, 255, 0.07) !important;
            color: rgba(255, 255, 255, 0.80) !important;
            border: 1px solid rgba(255, 255, 255, 0.14) !important;
            box-shadow: none !important;
        }
        .appointment-btn-secondary:hover {
            background: rgba(255, 255, 255, 0.13) !important;
        }
        </style>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="appointment-section">
            <div class="appointment-title">
                <div class="appointment-title-icon">📅</div>
                Book Your Appointment
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Dialog content
        appointment_date = st.date_input(
            "Preferred Date",
            value=datetime.now() + timedelta(days=1),
            min_value=datetime.now() + timedelta(days=1),
            max_value=datetime.now() + timedelta(days=30)
        )
        
        appointment_time = st.selectbox(
            "Preferred Time",
            [
                "09:00 AM", "09:30 AM", "10:00 AM", "10:30 AM",
                "11:00 AM", "11:30 AM", "02:00 PM", "02:30 PM",
                "03:00 PM", "03:30 PM", "04:00 PM", "04:30 PM"
            ]
        )
        
        patient_name = st.text_input(
            "Patient Name",
            value=st.session_state.patient_name if "patient_name" in st.session_state else ""
        )
        
        notes = st.text_area(
            "Additional Notes (Optional)",
            placeholder="Any specific concerns or questions for the doctor...",
            height=80
        )
        
        # Dialog buttons
        col_btn1, col_btn2 = st.columns(2)
        
        with col_btn1:
            if st.button("Cancel", key="cancel_appointment", use_container_width=True):
                st.session_state.selected_doctor = None
                st.rerun()
        
        with col_btn2:
            if st.button("Book Appointment", key="book_appointment_btn", use_container_width=True):
                if not patient_name.strip():
                    st.error("Please enter your name")
                else:
                    # Get prediction result
                    if "prediction_result" in st.session_state and st.session_state.prediction_result:
                        res = st.session_state.prediction_result
                        
                        # Create appointment record
                        appointment_datetime = f"{appointment_date.strftime('%B %d, %Y')} at {appointment_time}"
                        
                        # Create patient report
                        patient_report = {
                            "patient_name": patient_name,
                            "doctor_name": st.session_state.selected_doctor,
                            "appointment_time": appointment_datetime,
                            "age": res["inputs"]["age"],
                            "sex": "Male" if res["inputs"]["sex_enc"] else "Female",
                            "risk_score": res["score"],
                            "full_report": res,
                            "notes": notes,
                            "booked_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        }
                        
                        # Add to patient reports list
                        if "patient_reports" not in st.session_state:
                            st.session_state.patient_reports = []
                        
                        st.session_state.patient_reports.append(patient_report)
                        
                        # Mark as booked
                        st.session_state.appointment_booked = True
                        st.session_state.booked_appointment = patient_report
                        
                        st.rerun()
                    else:
                        st.error("No assessment data found. Please complete the assessment first.")
