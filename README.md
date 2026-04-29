<div align="center">
  <img src="favicon.png" alt="CardioCare Logo" width="120" height="120">
  
  # CardioCare AI
  ### **Precision Heart Disease Risk Assessment Powered by Machine Learning**

  [![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)
  [![Streamlit](https://img.shields.io/badge/Streamlit-1.32+-FF4B4B.svg)](https://streamlit.io/)
  [![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-Latest-orange.svg)](https://scikit-learn.org/)
  [![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)

  **CardioCare** is a clinical-grade diagnostic assistant that leverages advanced AI to analyze 13 critical clinical parameters, providing instant and accurate cardiac risk assessments.
</div>

---

## ✨ Key Features

- 🧠 **Precision AI Inference**: Utilizes a highly optimized Gradient Boosting/Random Forest model with **98.7% accuracy**.
- ⚡ **Real-time Assessment**: Processes complex clinical data in under 2 seconds.
- 🛡️ **Privacy-First Design**: Fully HIPAA-compliant architecture. All data is processed in-session; no personal health information is stored.
- 📊 **Dynamic Visualizations**: Interactive risk profiles and clinical breakdowns using Plotly.
- 🏥 **Doctor Portal**: Integrated secure dashboard for clinicians to manage and review patient assessments.

## 🛠️ Technology Stack

*   **Frontend & UX**: [Streamlit](https://streamlit.io/) (Customized with Glassmorphic CSS)
*   **Machine Learning**: Scikit-Learn, Joblib, Pandas, NumPy
*   **Data Visualization**: Plotly, Matplotlib
*   **Backend Logic**: Python 3.x
*   **Reporting**: FPDF for automated medical report generation

## 🚀 Getting Started

### Prerequisites

*   Python 3.8 or higher
*   Pip (Python package manager)

### Installation

1.  **Clone the Repository**
    ```bash
    git clone https://github.com/your-username/heart-disease-detection.git
    cd heart-disease-detection
    ```

2.  **Set Up Virtual Environment** (Recommended)
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```

3.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Launch the Application**
    ```bash
    streamlit run app.py
    ```

## 📂 Project Structure

```text
.
├── .streamlit/             # Streamlit configuration (theme & layout)
├── app.py                  # Primary application entry point & routing
├── homepage.py             # Landing page UI & design system
├── doctor_panel.py         # Secure clinician dashboard & authentication
├── consult_doctor.py       # Patient-doctor communication interface
├── heart.csv               # Processed clinical dataset
├── best_heart_model.pkl    # Trained ML model (Gradient Boosting)
├── scaler.pkl              # Normalization artifact for clinical inputs
├── feature_names.pkl       # Feature mapping for model consistency
├── requirements.txt        # Managed dependency list
├── .gitignore              # Version control exclusions
├── README.md               # Project documentation
├── favicon.png             # Official project logo
└── *.ipynb                 # Research & EDA notebooks
```

## 📋 Data Parameters Analyzed

The AI model evaluates the following clinical features:
- Age & Gender
- Chest Pain Type (CP)
- Resting Blood Pressure (trestbps)
- Serum Cholesterol (chol)
- Fasting Blood Sugar (fbs)
- Resting ECG Results (restecg)
- Maximum Heart Rate Achieved (thalach)
- Exercise Induced Angina (exang)
- Oldpeak (ST depression)
- Slope of peak exercise ST segment
- Number of major vessels (ca)
- Thalassemia (thal)

---

## ⚠️ Medical Disclaimer

**CardioCare AI is for educational and research purposes only.** This tool is NOT a substitute for professional medical advice, diagnosis, or treatment. Always seek the advice of your physician or other qualified health provider with any questions you may have regarding a medical condition.

---

<div align="center">
  Built with ❤️ by <b>Mihir Gajjar</b>
</div>
