# 💧 AQUAGUARD AI
### Intelligence for Safer Water.

<p align="center">
  <b>Know Your Water. Protect Your Health.</b>
</p>

<p align="center">
  An intelligent Machine Learning-powered platform for water quality analysis, potability prediction, Explainable AI, and data-driven insights.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB" />
  <img src="https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white" />
  <img src="https://img.shields.io/badge/Scikit--Learn-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white" />
  <img src="https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white" />
  <img src="https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy&logoColor=white" />
  <img src="https://img.shields.io/badge/Tailwind_CSS-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white" />
  <img src="https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white" />
</p>

---

## 🌊 Project Overview

**AquaGuard AI** is an intelligent, Machine Learning-driven water quality assessment platform designed to analyze key physicochemical parameters and predict water potability.

The platform combines predictive Machine Learning, Explainable AI (XAI), interactive data visualizations, and automated reporting to transform complex water quality measurements into meaningful insights.

By providing an accessible interface for water sample assessment, AquaGuard AI helps users understand water quality patterns, identify influential parameters, and make more informed decisions.

## 🎯 Problem Statement

Determining whether water is suitable for drinking requires analyzing multiple physical and chemical parameters. Traditional laboratory testing can be time-consuming and difficult to access.

AquaGuard AI addresses this challenge by using Machine Learning to analyze water quality measurements and predict whether a sample is classified as potable or non-potable.

## 💡 Project Objectives

- Develop an ML-based water potability prediction system.
- Analyze multiple physicochemical water quality parameters.
- Make model predictions more understandable through Explainable AI.
- Present meaningful insights using interactive visualizations.
- Generate structured water quality assessment reports.
- Maintain sample records for comparison and historical analysis.

## ⭐ Core Features

### 1. 🧠 Intelligent Water Potability Predictor
- Analyze water samples using nine physicochemical parameters.
- Predict potable or non-potable classification.
- Display prediction results in an easy-to-understand format.
- Provide data-driven assessment of submitted samples.

### 2. 🔍 Explainable AI & Water Quality Intelligence
- Understand which parameters influence predictions.
- Visualize feature importance and model explanations.
- Make Machine Learning outputs more interpretable.
- Highlight important factors affecting sample classification.

### 3. 📊 Advanced Water Quality Analytics
- Explore parameter distributions and relationships.
- Visualize water quality patterns through charts.
- Compare important physicochemical measurements.
- Present analytical insights through an interactive dashboard.

### 4. 📄 Water Safety Assessment & Smart PDF Reports
- Generate structured sample assessment reports.
- Include input measurements and prediction results.
- Present relevant analytical insights and visual summaries.
- Download reports for documentation and reference.

### 5. 🗂️ Water Sample Monitoring & Prediction History
- Maintain records of previous sample assessments.
- Review historical prediction results.
- Compare water sample measurements.
- Track changes across recorded samples.

## 🧪 Water Quality Parameters

AquaGuard AI uses the following nine parameters from the Water Potability Dataset:

| Parameter | Description |
|---|---|
| pH | Indicates acidity or alkalinity |
| Hardness | Measures dissolved calcium and magnesium |
| Solids | Represents total dissolved solids |
| Chloramines | Measures chloramine concentration |
| Sulfate | Represents sulfate concentration |
| Conductivity | Indicates electrical conductivity |
| Organic Carbon | Measures organic carbon content |
| Trihalomethanes | Represents trihalomethane concentration |
| Turbidity | Indicates water cloudiness |

**Target Variable:** `Potability`
- `1` – Potable class
- `0` – Non-potable class

## ⚙️ Machine Learning Workflow

1. **Data Collection** – Load the water potability dataset.
2. **Data Preprocessing** – Handle missing values and prepare features.
3. **Feature Analysis** – Explore relationships and important parameters.
4. **Model Training** – Train and evaluate suitable classification algorithms.
5. **Model Evaluation** – Assess performance using appropriate classification metrics.
6. **Model Saving** – Store the trained model for application inference.
7. **Prediction** – Generate predictions for new water samples.
8. **Explainability** – Interpret model outputs using Explainable AI techniques.

## 🛠️ Technology Stack

### Frontend
- React.js
- Vite
- Tailwind CSS
- Recharts
- Framer Motion
- Lucide Icons

### Backend
- Python
- Flask
- REST APIs

### Machine Learning & Data Processing
- Scikit-learn
- Pandas
- NumPy
- Joblib

### Explainable AI
- SHAP

### Data Visualization
- Recharts
- Matplotlib
- Seaborn

### Database & Reporting
- SQLite
- SQLAlchemy
- ReportLab

### Development Tools
- Visual Studio Code
- Git
- GitHub

> Include only the technologies that are actually implemented in your current project.

## 🏗️ System Architecture

```text
         USER
           |
           v
    REACT FRONTEND
           |
           v
      FLASK REST API
           |
           v
    DATA PREPROCESSING
           |
           v
   TRAINED ML MODEL
           |
      +----+-----+
      |          |
      v          v
  PREDICTION  EXPLAINABLE AI
      |          |
      +----+-----+
           |
           v
   ANALYTICS & REPORTS
           |
           v
    DATABASE / HISTORY
           |
           v
      USER RESULTS
```

## 📂 Dataset

**Dataset:** Water Potability Dataset

**File:** `water_potability.csv`

The dataset contains physicochemical measurements of water samples along with their potability labels.

The dataset is used for training and evaluating classification models that identify patterns associated with potable and non-potable samples.

## 🚀 Getting Started

### Prerequisites

- Python 3.x
- Node.js and npm
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/AquaGuard-AI.git
cd AquaGuard-AI
```

### 2. Backend Setup

```bash
python -m venv venv
```

Activate the environment:

**Windows:**
```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the backend:

```bash
python app.py
```

### 3. Frontend Setup

Open another terminal:

```bash
npm install
npm run dev
```

Open the local URL displayed by Vite in your browser.

> If your repository uses a different frontend directory or startup command, adjust these instructions accordingly.

## 📸 Project Screenshots

Add actual screenshots of your running application in the `screenshots/` folder.

### Main Dashboard
![AquaGuard AI Dashboard](screenshots/dashboard.png)

### Correlation matrix
![Correlation matrix](screenshots/Correlation matrix.png)

### model-comparison
![model comparison](screenshots/model-comparison.png)<img width="1920" height="1080" alt="Correlation matrix" src="https://github.com/user-attachments/assets/885a9b0f-a0c9-4349-b84b-470f4d945d92" />


### Water Quality Assessment Report
![PDF Report](screenshots/safetyandassessments.png)<img width="1920" height="1080" alt="Safety and Reports" src="https://github.com/user-attachments/assets/d0a11140-d154-4691-8889-ad310d3984a9" />


## 🔮 Future Scope

- **Real-Time Monitoring:** Integrate IoT sensors for continuous water quality tracking.
- **Advanced ML Models:** Explore improved algorithms and optimization techniques.
- **Mobile Application:** Extend water assessment capabilities to smartphones.
- **Geographical Mapping:** Visualize water quality patterns across locations.
- **Expanded Testing:** Include additional chemical and microbiological parameters.
- **Smart Alerts:** Notify users about potentially concerning sample results.
- **Cloud Integration:** Enable secure cloud-based sample record management.
- **Predictive Analytics:** Identify emerging water quality patterns and trends.


## 👩‍💻 Project Author

**Anjali Rout**

B.Tech Student | AI & Machine Learning Enthusiast

**Project:** AquaGuard AI – Water Quality Prediction and Analysis System

---

<p align="center">
  <b>💧 AQUAGUARD AI</b><br/>
  Intelligence for Safer Water.
</p>
