# Scam Shield AI 🛡️

### AI-Powered Job and Internship Scam Detection System

## 📌 About the Project

Scam Shield AI is an AI-powered web application designed to help students and job seekers identify potentially fraudulent job and internship opportunities.

The system analyzes job descriptions, company details, salary information, and suspicious keywords to identify possible scam indicators and generate risk assessments.

## 🎯 Objectives

- Detect potentially fraudulent job and internship offers.
- Protect students from recruitment scams.
- Identify suspicious payment and registration fee requests.
- Provide AI-based risk assessments.
- Encourage safe job application practices.

## ✨ Features

1. User Registration and Login
2. Personalized Dashboard
3. AI-Based Job Scam Detection
4. Company Risk Assessment
5. Analysis History
6. Profile Management
7. Password Change
8. Risk Score and Warning Indicators
9. Safety Recommendations

## 🛠️ Technologies Used

### Frontend
- HTML
- CSS
- JavaScript

### Backend
- Python
- Flask
- Flask-CORS

### Database
- MongoDB

### Machine Learning
- Scikit-learn
- TF-IDF Vectorization
- Logistic Regression

### Document Processing
- PyPDF
- Python-docx

## 🤖 Machine Learning

The project uses a TF-IDF vectorization and Logistic Regression pipeline to classify job-related text into three categories:

- Legitimate
- Suspicious
- Fraudulent
## Future Enhancements

- Improve job scam detection accuracy.
- Add more job and internship datasets.
- Enhance user experience and dashboard design.
- Improve AI-based risk assessment.

The model provides risk predictions to support safer decision-making.

## 📂 Project Structure

```text
Scam Shield AI/
│
├── backend/
│   ├── app.py
│   ├── requirements.txt
│   └── .env
│
├── datasets/
│   ├── EMSCAD.csv
│   ├── internship_dataset.csv
│   ├── student_scam_patterns.csv
│   └── combined_training_data.csv
│
├── frontend/
│   ├── index.html
│   ├── css/
│   ├── js/
│   ├── images/
│   └── pages/
│
├── ml_model/
│   ├── saved/
│   └── training/
│
└── README.md
## Project Maintenance

The project documentation is maintained to help users understand the system setup, features, and technologies.
