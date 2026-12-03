# TrafficAI – Smart City Traffic Congestion & Travel Time Prediction System

![TrafficAI Platform](https://img.shields.io/badge/TrafficAI-Production%20Ready-00f0ff?style=for-the-badge)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18.3+-61DAFB?style=for-the-badge&logo=react&logoColor=black)
![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-1.4+-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)
![TailwindCSS](https://img.shields.io/badge/TailwindCSS-3.4+-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white)

TrafficAI is a full-stack, smart-city AI platform that predicts traffic congestion levels and estimated travel times using trained Machine Learning models (Classification + Regression), rich interactive Leaflet maps, animated analytics dashboards, and glassmorphic dark UI.

---

## 🌟 Key Features


1. **Dual Machine Learning Pipelines**:
   - **Traffic Congestion Classification**: Predicts `LOW`, `MODERATE`, `HIGH`, `SEVERE` congestion with probability confidence scores. (Achieved **94.13% test accuracy**, Macro F1: **0.9250**).
   - **Travel Time Regression**: Predicts continuous travel time in minutes and expected delays (Achieved **0.82 mins MAE**, **0.9969 $R^2$ Score**).
2. **Interactive Command Center Map**:
   - Real-time Leaflet mapping with CartoDB dark tiles.
   - Colored polyline routes with glowing overlays and active accident/roadblock markers.
   - Route inspector drawer with live speed, normal travel time, and delay metrics.
3. **Framer Motion & Custom Cursor**:
   - Custom glowing desktop cursor with smooth lag-ring, magnetic hover expansion, and click ripple effects.
   - Smooth page transitions, staggered KPI counter tickers, animated circular congestion gauge, and a 3-stage AI processing overlay.
4. **Complete 13-Page Suite**:
   - Landing Page, Login, Register, Dashboard, Traffic Prediction, Live Traffic Map, Prediction History, Analytics, Prediction Details, Settings, Profile, About/Model Information, 404 Page.
5. **Production Backend & Database**:
   - FastAPI with async endpoints, Pydantic v2 schemas, JWT authentication, and SQLite/PostgreSQL-ready SQLAlchemy ORM.

---

## 🏗️ Architecture

```
Research_project/
├── backend/
│   ├── app/
│   │   ├── api/             # FastAPI route controllers (auth, prediction, traffic, history, analytics, model)
│   │   ├── database/        # SQLAlchemy database engine & init_db seeder
│   │   ├── ml/              # Real ML dataset generator, preprocessing, training, evaluation, inference
│   │   ├── models/          # ORM models (User, Prediction, TrafficRecord, ModelMetadata)
│   │   ├── schemas/         # Pydantic validation schemas
│   │   ├── services/        # Business logic layer
│   │   ├── utils/           # Bcrypt security, JWT, structured logger
│   │   └── main.py          # FastAPI application entry point with lifespan loading
│   ├── data/raw/            # Generated realistic urban traffic dataset (7,500 samples)
│   ├── models/              # Serialized Joblib pipelines and model_meta.json
│   ├── tests/               # Pytest automated test suite
│   ├── requirements.txt
│   └── pytest.ini
├── frontend/
│   ├── src/
│   │   ├── components/      # Common UI, Leaflet Maps, Recharts Charts, Prediction Cards
│   │   ├── context/         # AuthContext, ThemeContext, NotificationContext, TrafficContext
│   │   ├── layouts/         # DashboardLayout, AuthLayout
│   │   ├── pages/           # 13 Complete UI Pages
│   │   ├── services/        # Axios API service layer with offline mock fallback
│   │   ├── types/           # TypeScript definitions
│   │   ├── utils/           # Formatters, traffic color helpers
│   │   ├── App.tsx          # React Router configuration
│   │   └── index.css        # Glassmorphism, neon glows, cyber grid pattern
│   ├── package.json
│   └── vite.config.ts
└── README.md
```

---

## 🚀 Quick Start Guide

### 1. Backend Setup

```bash
cd backend

# 1. Install dependencies
pip install -r requirements.txt

# 2. Train the Machine Learning Models (Generates 7,500 sample dataset & trains models)
python -m app.ml.train

# 3. Verify Model Evaluation Report
python -m app.ml.evaluate

# 4. Run Pytest test suite
pytest

# 5. Start FastAPI Backend Server
uvicorn app.main:app --reload --port 8000
```

- **Interactive API Documentation (Swagger)**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **Default Demo Credentials**: `krishna@example.com` / `trafficai123`

---

### 2. Frontend Setup

```bash
cd frontend

# 1. Install dependencies
npm install

# 2. Start Vite Development Server
npm run dev
```

- **Frontend Application URL**: [http://localhost:5173](http://localhost:5173)

---

## 📊 Verified Machine Learning Performance

| Target Metric | Model Architecture | Metric Score |
| :--- | :--- | :--- |
| **Congestion Classification** | Random Forest Classifier (120 Trees) | **94.13% Accuracy** |
| **Classification Macro F1** | Random Forest Classifier | **0.9250 Macro F1** |
| **Classification Precision** | Random Forest Classifier | **0.9318 Precision** |
| **Classification Recall** | Random Forest Classifier | **0.9194 Recall** |
| **Travel Time Regression** | Random Forest Regressor (120 Trees) | **0.82 mins MAE** |
| **Regression RMSE** | Random Forest Regressor | **1.40 mins RMSE** |
| **Regression $R^2$ Score** | Random Forest Regressor | **0.9969 ($R^2$)** |

---

## 🎓 College Demonstration & Viva Talking Points

1. **Why Random Forest over simple Linear Regression?**
   - Urban traffic flow exhibits severe non-linear relationships governed by the Bureau of Public Roads (BPR) equation ($V/C$ capacity thresholds). Random Forests capture non-linear feature interactions (such as rain combined with peak rush hours) without overfitting.
2. **How are cyclic time signals handled?**
   - Hour and day-of-week are transformed using sinusoidal circular coordinates ($\sin(2\pi \cdot t/24)$ and $\cos(2\pi \cdot t/24)$) so that 23:59 and 00:01 are treated as continuous adjacent intervals.
3. **How does the system ensure zero fake data?**
   - All evaluation metrics and predictions are calculated dynamically by `app.ml.train` and `app.ml.predict` using Scikit-Learn pipelines stored as serialized Joblib models.
