# 🛒 E-Commerce Analytics & Customer Intelligence Platform

![Python](https://img.shields.io/badge/Python-3.12-blue)
![SQLite](https://img.shields.io/badge/SQLite-Database-green)
![Power BI](https://img.shields.io/badge/PowerBI-Dashboard-yellow)
![Machine Learning](https://img.shields.io/badge/MachineLearning-RandomForest-orange)
![License](https://img.shields.io/badge/License-MIT-red)

A production-style end-to-end analytics pipeline that transforms raw e-commerce transactions into business insights and predictive customer intelligence using **SQL, Python, Power BI, and Machine Learning**.

---

# 📌 Project Overview

Modern e-commerce businesses generate thousands of customer transactions, product purchases, payment records, reviews, and inventory updates every day. Raw transactional records alone can't support strategic decisions — this project simulates a real-world e-commerce environment by designing a normalized relational database, generating realistic synthetic transactional data, performing SQL-based business analysis, building an interactive Power BI dashboard, and training a Machine Learning model to predict customer churn.

The platform helps answer questions such as revenue trends, top-performing products, customer purchasing behavior, payment preferences, and customer churn prediction — the same end-to-end workflow followed by Data Analysts and Data Scientists in production environments.

---

# 🔄 Project Workflow

```
Synthetic Data Generation
          │
          ▼
SQLite Database
          │
          ▼
SQL Analytics
          │
          ▼
Python Data Analysis
          │
          ▼
Power BI Dashboard
          │
          ▼
Feature Engineering
          │
          ▼
Random Forest Classifier
          │
          ▼
Customer Churn Prediction
```

---

# 🏗️ System Architecture

```
SQLite Database
        │
        ▼
Python (Pandas + SQL Analysis)
        │
        ▼
Machine Learning
(Random Forest)
        │
        ▼
Power BI Dashboard
```

---

# 🛠️ Tech Stack

| Layer | Technology |
|--------|------------|
| Database | SQLite, SQL |
| Data Generation | Python, Faker |
| Data Analysis | Pandas, NumPy |
| Visualization | Matplotlib, Power BI |
| Machine Learning | Scikit-Learn |
| IDE | VS Code |
| Version Control | Git & GitHub |

---

# 🗄️ Database Design

A normalized relational database of eight interconnected tables — Customers, Categories, Products, Inventory, Orders, Order Items, Payments, Reviews — linked via primary/foreign keys to accurately model a real-world e-commerce system.

## ER Diagram

![ER Diagram](images/er_diagram.png)

---

# 📊 SQL Analytics

- Revenue by category
- Monthly sales trends
- Top-selling products
- Payment method analysis
- Customer behavior insights

---

# 🐍 Python Analytics

Python was used for:
- Data cleaning
- Exploratory Data Analysis (EDA)
- Business analytics
- Feature engineering
- Visualization using Matplotlib

---

# 📈 Power BI Dashboard

An interactive Power BI dashboard providing executive-level business insights.

## Dashboard Features

- Total Revenue, Orders, Customers, and AOV KPIs
- Revenue by category and by year (with year filter)
- Orders by payment method
- Top products by revenue
- Customer rating distribution

## Dashboard Preview

![Dashboard](images/dashboard.png)

---

# 🤖 Machine Learning

Customer-level behavioral features were engineered from transactional data and used to train a Random Forest classifier that predicts customer churn.

### Features Used
- Total Orders
- Total Amount Spent
- Average Order Value
- Average Customer Rating

These engineered features aggregate raw transactional records into customer-level behavioral indicators suitable for predictive modeling.

## Model Performance

| Metric | Result |
|---|---|
| Algorithm | Random Forest Classifier |
| Accuracy | 64.7% |
| Training Samples | 6,400 |
| Test Samples | 1,600 |
| Features | 4 |

> The dataset is synthetically generated for educational purposes — the goal of the ML module is to demonstrate an end-to-end predictive analytics workflow, not to maximize accuracy. The churn target and predictive features were intentionally designed to avoid data leakage, ensuring the model learns genuine customer behavior rather than memorizing the churn definition.

## Feature Importance

1. Total Amount Spent
2. Average Order Value
3. Total Orders
4. Average Customer Rating

![Feature Importance](images/feature_importance.png)

---

# 📁 Project Structure

The project follows a modular structure similar to production analytics projects, separating database, analytics, visualization, and machine learning components.

```
Ecommerce-Analytics/
│
├── data/
│   ├── ecommerce.db
│   └── csv/
│
├── docs/
│
├── images/
│   ├── dashboard.png
│   ├── er_diagram.png
│   └── feature_importance.png
│
├── machine_learning/
│   ├── feature_engineering.py
│   ├── customer_churn_dataset.csv
│   ├── customer_churn_model.pkl
│   ├── predictions.csv
│   └── classification_report.txt
│
├── powerbi/
│   └── Ecommerce_Analytics.pbix
│
├── python/
│
├── sql/
│
├── README.md
├── requirements.txt
└── LICENSE
```

---

# 🚀 Getting Started

```bash
git clone https://github.com/<your-username>/Ecommerce-Analytics.git
cd Ecommerce-Analytics
pip install -r requirements.txt

python python/generate_data.py           # generate database
python python/run_analysis.py            # run analytics
python machine_learning/feature_engineering.py   # train churn model
```

Open the Power BI dashboard using Microsoft Power BI Desktop:
```
powerbi/Ecommerce_Analytics.pbix
```

---

# 📌 Future Enhancements

- Customer Lifetime Value (CLV) Prediction
- Product Recommendation System
- Sales Forecasting
- Streamlit Deployment

---

# 👩‍💻 Author

**Ushaswi Karuturi**
Biomedical Engineering Student
AI • Machine Learning • Data Analytics

---

### ⭐ If you found this project interesting, consider giving it a star!