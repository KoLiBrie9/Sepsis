
# Sepsis Digital Twin : CNN MedReal2Sim

Early detection of sepsis in ICU patients using physics-informed deep learning and real-time monitoring. Developed at the Centre Hospitalier de Saint-Denis.

---

## Research Question

How can a medical digital twin enable early and interpretable detection of sepsis, while providing predictions that are patient specific and actionable in a clinical setting?

---

## Project Structure

```
├── notebook/
│   ├── 01_prepare_windows.ipynb   # Data preprocessing & sliding windows
│   ├── CNN.ipynb                  # Baseline CNN MedReal2Sim (AUROC 0.67)
│   ├── CNN_2_PINN.ipynb           # Physics-Informed V2.0 (AUROC 0.71)
│   ├── TCN.ipynb                  # Temporal Convolutional Network
│   ├── TFN.ipynb                  # Temporal Fusion Network
│   ├── Transf_XGBOOST.ipynb       # Transformer + XGBoost (AUROC 0.76)
│   └── pdf.ipynb                  # Automated clinical report generation
├── docker-compose.yml             # InfluxDB + Grafana stack
└── models/                        # Saved model weights
```


---

## Architecture

The baseline model combines a 1D CNN encoder on raw vital signs with hand-crafted dynamic features (last value, delta, std, slope) and two output heads: sepsis risk classification at t+6h and vital sign regression.

The Physics-Informed V2.0 adds physiological variability features grounded in Seely & Macklem (2004) and Ahmad et al. (2009): time-domain HRV metrics (SD, RMSSD, pNN50), spectral analysis (FFT: LF/HF ratio) and sample entropy.

---

## Real-Time Monitoring

The system includes a complete monitoring pipeline:
- **InfluxDB** : time-series storage for observed and predicted vitals
- **Grafana** : real-time dashboard with risk gauge and observed vs predicted charts
- **PDF reports** : automated per-patient clinical reports with SHAP and LIME explanations

---

## Installation

```bash
git clone https://github.com/KoLiBrie9/Sepsis.git
cd Sepsis
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Start the monitoring stack:

```bash
docker-compose up -d
```

---

## Data

This project uses an ICU time-series dataset with 17 physiological variables (HR, MAP, SBP, DBP, Resp, O2Sat, Temp, FiO2, SaO2, PaCO2, pH, Lactate, Glucose, Creatinine, Potassium, WBC, Platelets) and hourly SepsisLabel annotations. The dataset is not included in this repository for patient confidentiality reasons.

---

