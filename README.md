# 🛡️ Insider Threat Detection Using Machine Learning

An AI-powered cybersecurity system that detects suspicious insider behavior by analyzing user login activity, device usage, HTTP activity, and behavioral patterns.

## 🚀 Live Demo
https://insider-threat-detection-8bkj3lahhaadveyaaaqzpx.streamlit.app/

## 📌 Project Overview


Insider threats occur when authorized users misuse their access to an organization's systems or data.

This project uses machine learning to identify unusual user behavior and assign behavioral risk indicators to users.

The system combines:

- Isolation Forest
- K-Means Clustering
- Random Forest

to analyze user activity and detect potentially risky behavior.

## 🎯 Objectives

- Detect unusual user behavior
- Identify anomalous users
- Classify potentially high-risk users
- Analyze behavioral patterns
- Provide an interactive security dashboard

## 📊 Dataset

The project uses the CERT Insider Threat Dataset.

The dataset contains different types of user activity including:

- Login activity
- Device activity
- HTTP activity
- User behavior

## ⚙️ System Architecture

CERT Dataset
↓
Data Processing
↓
Feature Engineering
↓
Behavioral Features
↓
Machine Learning
↓
Risk Analysis
↓
Streamlit Dashboard

## 🤖 Machine Learning Algorithms

### 1. Isolation Forest

Used for detecting anomalous user behavior.

### 2. K-Means Clustering

Used to group users according to similar behavioral patterns.

### 3. Random Forest

Used for supervised classification of normal and insider users.

## 📥 Input

The system uses user activity data such as:

- Login records
- Logoff records
- Device connections
- HTTP requests
- URLs
- Domains
- After-hours activity

## 📤 Output

The system produces:

- Anomaly detection
- Risk scores
- High-risk users
- User behavior clusters
- Normal/insider classification
- Interactive dashboard visualizations

## 📈 Current Results

The dashboard currently analyzes:

- 1,000 users
- 50 detected anomalies
- 44 high-risk users

## 🛠️ Technologies Used

- Python
- Pandas
- Scikit-learn
- Streamlit
- Plotly
- Git
- GitHub

## 📁 Project Structure

```text
Insider-Threat-Detection/
│
├── dashboard/
│   └── app.py
│
├── data/
│   └── user_features.csv
│
├── dataset/
│   └── CERT dataset
│
├── models/
│   ├── isolation_forest.pkl
│   ├── kmeans.pkl
│   ├── random_forest.pkl
│   └── scaler.pkl
│
├── results/
│   └── insider_threat_results.csv
│
├── src/
│   ├── inspect_dataset.py
│   ├── inspect_answers.py
│   ├── create_features.py
│   └── train_models.py
│
├── requirements.txt
└── README.md
