# 🧠 AI-Based Pricing Anomaly Detection System for Retail Organizations

An end-to-end Machine Learning powered Decision Support System (DSS) that detects abnormal pricing patterns across large retail product catalogs and enables data-driven pricing decisions.

---

## 🚀 Project Overview

Retail organizations manage thousands of products across multiple categories, brands, and pricing strategies. Monitoring pricing behavior manually is inefficient and often fails to detect anomalies such as:

- Incorrect discount configurations
- Pricing inconsistencies across categories
- Excessive discounting leading to margin loss
- Data entry errors

This project solves the problem by building an **AI-driven anomaly detection system** that automatically identifies products with abnormal pricing behavior.

The system combines:
- Machine Learning (Isolation Forest)
- Interactive Web Dashboard (Flask)
- Data Visualization (Plotly)
- Production Deployment (Docker + Cloud)

---

## 🎯 Business Problem

Manual pricing monitoring:
- ❌ Time-consuming
- ❌ Error-prone
- ❌ Not scalable
- ❌ Reactive instead of proactive

Solution:

> Detect pricing risks automatically and enable managers to focus only on high-risk products.

---

## 🏗️ System Architecture
Dataset → Feature Engineering → Isolation Forest Model
→ Flask Web App → Dashboard Interface → Cloud Deployment


### Layers:

- **Data Layer**: BigBasket SKU dataset (27K+ products)
- **Processing Layer**: Cleaning + feature engineering (discount %, category baseline)
- **AI Layer**: Isolation Forest anomaly detection
- **Application Layer**: Flask backend
- **Presentation Layer**: Interactive dashboards
- **Deployment Layer**: Docker + Cloud (Render)

---

## 🤖 Machine Learning Approach

### Model Used:
**Isolation Forest (Unsupervised Anomaly Detection)**

### Why Isolation Forest?

- No labeled anomaly data required
- Efficient for large datasets
- Detects rare and abnormal patterns effectively

### What it detects:

- Unusual discount levels
- Price vs category mismatch
- High discount dependency
- Abnormal pricing combinations

---

## 📊 Features Used

- Sale Price
- Market Price
- Discount Percentage
- Category-level pricing patterns
- Brand discount behavior
- Product ratings

---

## 🖥️ Web Application Features

### 1️⃣ KPI Dashboard
- Total SKUs
- Category distribution
- Discount insights
- Pricing health metrics

### 2️⃣ Analytics Dashboard
- Category vs SKU distribution
- Discount % distribution
- Brand discount dependence
- Price vs discount analysis

### 3️⃣ Risk Detection Panel
- SKU-level anomaly detection
- Anomaly score display
- Top anomalous products
- Interactive product selection

---

## ⚙️ Tech Stack

- **Python**
- **Pandas, NumPy**
- **Scikit-learn**
- **Flask**
- **Plotly**
- **Docker**
- **Render (Cloud Deployment)**

---

## 🌐 Live Demo

👉 https://retail-pricing-decision-system.onrender.com/

---

## 📁 Project Structure
├── data/ # Dataset
├── notebooks/ # EDA + model development
├── artifacts/ # Saved models & payloads
├── webapp/ # Flask app (templates, routes)
├── static/ # CSS & assets
├── Dockerfile # Containerization
├── requirements.txt # Dependencies
└── README.md

## 📸 Screenshots

### 🏠 Executive Dashboard
Overview of key pricing KPIs including total SKUs, category distribution, and discount insights.

![Dashboard](assets/dashboard.png)

---

### 📊 Analytics Dashboard
Interactive visualizations to analyze pricing patterns across categories, brands, and discount distributions.

![Analytics](assets/charts.png)
![Analytics](assets/charts2.png)


---

### 🚨 Risk Detection Panel
AI-powered anomaly detection interface showing flagged products, anomaly scores, and risk indicators.

![Risk](assets/predictions.png)
![Risk](assets/predictions2.png)


---

### 🔍 SKU-Level Risk Check
Interactive product-level analysis allowing managers to inspect anomaly scores for individual SKUs.

![SKU Check](assets/sku_check.png)