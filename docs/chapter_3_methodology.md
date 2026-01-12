# CHAPTER 3: METHODOLOGY

## 3.1 Introduction

This chapter presents the methodology employed in developing and evaluating the Emergency Alert System for schools. The methodology encompasses the research design, system architecture, data collection procedures, data preprocessing techniques, feature engineering approaches, machine learning model development, and evaluation metrics used throughout the project.

## 3.2 Research Design

### 3.2.1 Research Approach

This study adopts a **design science research methodology** combined with **quantitative analysis** to develop and validate an emergency alert system. The research follows an iterative development process with continuous evaluation and refinement.

**Research Phases:**
1. **Requirements Analysis** - Identifying emergency alert types and system requirements
2. **System Design** - Developing mobile app, backend, and dashboard architectures
3. **Implementation** - Building Flutter mobile app, Django backend, and React admin dashboard
4. **Data Collection** - Gathering alert data and performance metrics
5. **Model Development** - Creating predictive models for alert classification and success prediction
6. **Evaluation** - Validating system performance and model accuracy

### 3.2.2 Research Questions

The study addresses the following research questions:
1. How can emergency alerts be efficiently transmitted from mobile devices to administrative systems in real-time?
2. What factors influence the success rate of emergency alert delivery?
3. Can machine learning models accurately predict alert success and classify alert types?
4. What are the optimal system performance metrics for emergency alert systems in educational settings?

## 3.3 System Architecture

### 3.3.1 Overall Architecture

The Emergency Alert System follows a **three-tier client-server architecture**:

```
┌─────────────────┐
│  Flutter Mobile │ ◄──── Firebase Authentication
│      App        │
└────────┬────────┘
         │ HTTPS/REST API
         ▼
┌─────────────────┐
│  Django Backend │ ◄──── MySQL Database
│   (REST API)    │ ◄──── Token Auth
└────────┬────────┘
         │ REST API
         ▼
┌─────────────────────────┐
│ Admin Dashboards        │
│ - Django Templates      │
│ - React SPA            │
└─────────────────────────┘
```

**Components:**
- **Mobile Application (Flutter)**: Client-side interface for sending emergency alerts
- **Backend Server (Django)**: RESTful API server for data management and business logic
- **Admin Dashboards**: Web-based interfaces for monitoring and analytics
- **Database (MySQL)**: Persistent data storage for alerts, users, and notifications
- **Firebase**: Authentication and real-time capabilities

### 3.3.2 Technology Stack

| Layer | Technology | Version | Purpose |
|-------|-----------|---------|---------|
| **Mobile** | Flutter | Latest | Cross-platform mobile app development |
| **Backend** | Django | 5.2.7 | Web framework and REST API |
| **API** | Django REST Framework | Latest | RESTful API development |
| **Database** | MySQL | Latest | Relational database |
| **Auth** | Firebase Auth | Latest | User authentication |
| **Real-time** | Firebase Firestore | Latest | Real-time data sync |
| **Frontend** | React | Latest | Admin dashboard SPA |
| **Data Analysis** | Python | 3.14 | Data processing and ML |
| **ML Libraries** | scikit-learn | Latest | Machine learning models |
| **Visualization** | Chart.js | Latest | Dashboard visualizations |

### 3.3.3 Authentication System

**Dual Authentication Architecture:**
1. **Firebase Authentication**: User-facing authentication with email/password
2. **Django Token Authentication**: Backend API access control

**Authentication Flow:**
```
User Login → Firebase Auth → Extract Username → Django Token Auth → API Access
```

## 3.4 Data Collection

### 3.4.1 Alert Types

The system supports **22 distinct alert types** categorized by urgency and context:

**Critical Alerts:**
- SOS (Emergency)
- Injury
- Sick
- Medicine

**Comfort Needs:**
- Bathroom
- Thirsty
- Hungry
- Tired

**Emotional Support:**
- Upset
- Scared
- Overwhelmed
- Uncomfortable

**Educational Assistance:**
- Help
- Attention
- Question
- Break

**Social Needs:**
- Play
- Friend

**Environmental Factors:**
- TooLoud
- TooHot
- TooCold

### 3.4.2 Data Sources

**Primary Data Collection:**
- **Alert Dataset**: Real-time alerts generated from mobile app (alerts_dataset.csv)
- **Performance Metrics**: System performance indicators (performance_metrics.csv)

**Alert Data Schema:**
```python
{
    'alert_id': Integer (Primary Key),
    'user_id': Integer (Foreign Key),
    'alert_type': String (22 categories),
    'latitude': Float (GPS coordinate),
    'longitude': Float (GPS coordinate),
    'send_time': DateTime,
    'receive_time': DateTime,
    'latency_s': Float (seconds),
    'device_type': String (Android/iOS),
    'success': Boolean,
    'acknowledged': Boolean
}
```

### 3.4.3 Data Collection Procedures

**Mobile App Data Flow:**
1. User selects alert type
2. System requests location permission
3. GPS coordinates captured
4. Alert sent to Django backend with timestamp
5. Backend records receive_time and calculates latency
6. Success/failure status logged
7. Offline alerts queued in Firestore for retry

## 3.5 Data Preprocessing

### 3.5.1 Data Cleaning

**Missing Value Handling:**
```python
# Identify missing values
missing_values = df.isnull().sum()

# Strategy: Mean imputation for numeric, mode for categorical
numeric_cols = df.select_dtypes(include=[np.number]).columns
df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].mean())
```

**Duplicate Detection:**
```python
duplicates = df.duplicated().sum()
df = df.drop_duplicates()
```

**Outlier Detection:**
Using **Z-score method** with threshold of 3 standard deviations:
```python
from scipy.stats import zscore
z_scores = np.abs(zscore(df.select_dtypes(include=[np.number])))
outliers = (z_scores > 3).sum(axis=0)
```

### 3.5.2 Data Type Conversion

**DateTime Conversion:**
```python
df['send_time'] = pd.to_datetime(df['send_time'])
df['receive_time'] = pd.to_datetime(df['receive_time'])
```

**Categorical Encoding:**
- Alert types: Label encoding for ML models
- Device types: One-hot encoding
- Success status: Binary (0/1)

## 3.6 Feature Engineering

### 3.6.1 Temporal Features

**Derived Time-based Features:**
```python
# Time delta between send and receive
df['time_delta'] = (df['receive_time'] - df['send_time']).dt.total_seconds()

# Hour of day (0-23)
df['hour_of_day'] = df['send_time'].dt.hour

# Day of week (0=Monday, 6=Sunday)
df['day_of_week'] = df['send_time'].dt.dayofweek

# Weekend indicator
df['is_weekend'] = df['day_of_week'].isin([5, 6]).astype(int)
```

### 3.6.2 Aggregated Features

**Alert Statistics by Type:**
```python
alert_stats = df.groupby('alert_type').agg({
    'latency_s': ['mean', 'max', 'min'],
    'success': 'mean'
})
```

**Device Performance:**
```python
device_stats = df.groupby('device_type').agg({
    'latency_s': 'mean',
    'success': 'mean'
})
```

### 3.6.3 Geospatial Features

**Location-based Features:**
- Latitude and longitude coordinates
- Distance from school center (if applicable)
- Location accuracy indicator

## 3.7 Exploratory Data Analysis (EDA)

### 3.7.1 Univariate Analysis

**Distribution Analysis:**
- Histograms with KDE for numeric variables
- Frequency distributions for categorical variables
- Summary statistics (mean, median, mode, std dev)

```python
for col in df.select_dtypes(include=[np.number]).columns:
    sns.histplot(df[col], kde=True)
    plt.title(f'Distribution of {col}')
```

### 3.7.2 Bivariate Analysis

**Correlation Analysis:**
```python
corr_matrix = df.select_dtypes(include=[np.number]).corr()
sns.heatmap(corr_matrix, annot=True, cmap='coolwarm')
```

**Pairplot Analysis:**
```python
sns.pairplot(df.select_dtypes(include=[np.number]))
```

### 3.7.3 Multivariate Analysis

- Alert type vs. success rate analysis
- Device type vs. latency analysis
- Temporal patterns in alert distribution

## 3.8 Machine Learning Model Development

### 3.8.1 Problem Formulation

**Two Classification Tasks:**

**Task 1: Alert Success Prediction (Binary Classification)**
- **Target Variable**: `success` (0 = Failed, 1 = Success)
- **Objective**: Predict whether an alert will be successfully delivered
- **Features**: latency_s, hour_of_day, day_of_week, device_type, location

**Task 2: Alert Type Classification (Multi-class Classification)**
- **Target Variable**: `alert_type` (22 categories)
- **Objective**: Classify the type of alert based on behavioral patterns
- **Features**: All numeric features except alert_type

### 3.8.2 Model Selection

**Algorithm Choice: Random Forest Classifier**

**Justification:**
- Handles both binary and multi-class classification
- Robust to overfitting with proper hyperparameter tuning
- Provides feature importance rankings
- Non-parametric (no distribution assumptions)
- Handles non-linear relationships
- Resistant to outliers

**Alternative Models Considered:**
- Logistic Regression (baseline)
- Support Vector Machines (SVM)
- Gradient Boosting (XGBoost, LightGBM)
- Neural Networks (for larger datasets)

### 3.8.3 Data Splitting Strategy

**Train-Test Split:**
```python
from sklearn.model_selection import train_test_split

X_train, X_test, y_train, y_test = train_test_split(
    X, y, 
    test_size=0.2,      # 80% train, 20% test
    random_state=42,    # Reproducibility
    stratify=y          # Maintain class distribution
)
```

### 3.8.4 Model Training

**Random Forest Configuration:**
```python
from sklearn.ensemble import RandomForestClassifier

clf = RandomForestClassifier(
    n_estimators=100,      # Number of trees
    max_depth=5,           # Maximum tree depth (prevent overfitting)
    random_state=42,       # Reproducibility
    min_samples_split=2,   # Minimum samples to split node
    min_samples_leaf=1     # Minimum samples in leaf node
)

clf.fit(X_train, y_train)
```

### 3.8.5 Feature Scaling

**StandardScaler for Improved Performance:**
```python
from sklearn.preprocessing import StandardScaler

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)
```

## 3.9 Model Evaluation

### 3.9.1 Evaluation Metrics

**Binary Classification Metrics:**
- **Accuracy**: Overall correctness
- **Precision**: True Positives / (True Positives + False Positives)
- **Recall**: True Positives / (True Positives + False Negatives)
- **F1-Score**: Harmonic mean of Precision and Recall
- **ROC-AUC**: Area Under Receiver Operating Characteristic Curve

**Multi-class Classification Metrics:**
- **Accuracy**: Overall correctness across all classes
- **Macro-averaged F1**: Unweighted mean of F1 scores per class
- **Weighted F1**: Weighted mean considering class imbalance
- **Confusion Matrix**: Detailed classification breakdown

### 3.9.2 Cross-Validation

**5-Fold Stratified Cross-Validation:**
```python
from sklearn.model_selection import cross_val_score

cv_scores = cross_val_score(
    clf, X_scaled, y,
    cv=5,                  # 5 folds
    scoring='accuracy'
)

mean_cv_accuracy = cv_scores.mean()
std_cv_accuracy = cv_scores.std()
```

**Purpose:**
- Detect overfitting
- Provide robust performance estimates
- Reduce variance in evaluation
- Ensure generalization capability

### 3.9.3 Overfitting Detection

**Signs of Overfitting:**
- Train accuracy >> Test accuracy
- High variance in cross-validation scores
- Perfect (1.0) accuracy on small datasets
- Single feature with >90% importance

**Mitigation Strategies:**
- Limit max_depth in Random Forest
- Increase min_samples_leaf
- Use cross-validation for final evaluation
- Collect more training data
- Apply regularization techniques

### 3.9.4 Feature Importance Analysis

**Random Forest Feature Importance:**
```python
feature_importance = pd.DataFrame({
    'feature': feature_names,
    'importance': clf.feature_importances_
}).sort_values('importance', ascending=False)
```

**Visualization:**
- Horizontal bar charts of top 10 features
- Importance threshold analysis for feature selection

### 3.9.5 Confusion Matrix Analysis

**Binary Classification:**
```python
from sklearn.metrics import confusion_matrix

cm = confusion_matrix(y_test, y_pred)
# [[TN, FP],
#  [FN, TP]]
```

**Multi-class Classification:**
- Full confusion matrix showing all class predictions
- Identifies commonly confused classes
- Guides targeted model improvements

### 3.9.6 ROC Curve Analysis

**ROC-AUC for Binary Classification:**
```python
from sklearn.metrics import roc_curve, roc_auc_score

fpr, tpr, thresholds = roc_curve(y_test, y_pred_proba)
auc_score = roc_auc_score(y_test, y_pred_proba)
```

**Interpretation:**
- AUC = 1.0: Perfect classifier
- AUC = 0.9-1.0: Excellent
- AUC = 0.8-0.9: Good
- AUC = 0.7-0.8: Fair
- AUC = 0.5: Random classifier

## 3.10 Visualization and Reporting

### 3.10.1 Dashboard Visualizations

**Chart.js Interactive Charts:**
- **Pie Charts**: Alert type distribution, acknowledgement status
- **Doughnut Charts**: Notification status breakdown
- **Line Charts**: Alert trends over 30 days
- **Bar Charts**: Hourly distribution, top users
- **Horizontal Bar Charts**: User activity rankings

### 3.10.2 Statistical Visualizations

**Matplotlib/Seaborn Plots:**
- Histograms with KDE
- Box plots for outlier detection
- Scatter plots for relationships
- Heatmaps for correlations
- Pair plots for multivariate analysis

### 3.10.3 Model Performance Visualizations

- Confusion matrices (heatmaps)
- ROC curves
- Feature importance charts
- Cross-validation score distributions

## 3.11 System Performance Metrics

### 3.11.1 Key Performance Indicators (KPIs)

**Alert System KPIs:**
- Total Alerts Count
- Alerts Today
- Alerts This Week
- Unacknowledged Alert Rate
- Average Response Time (latency)
- Alert Success Rate
- Active Users Count

### 3.11.2 Real-time Monitoring

**Dashboard Features:**
- Real-time KPI cards
- Alert feed with suggested actions
- User activity tracking
- System health monitoring
- Performance trend analysis

## 3.12 Tools and Software

### 3.12.1 Development Tools

| Tool | Version | Purpose |
|------|---------|---------|
| Visual Studio Code | Latest | Primary IDE |
| Android Studio | Latest | Android emulator |
| Git | Latest | Version control |
| Postman | Latest | API testing |

### 3.12.2 Python Libraries

```python
# Data Processing
import pandas as pd
import numpy as np

# Visualization
import matplotlib.pyplot as plt
import seaborn as sns

# Machine Learning
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import accuracy_score, classification_report
from sklearn.preprocessing import StandardScaler

# Statistical Analysis
from scipy.stats import zscore, ttest_ind
```

### 3.12.3 Deployment Environment

- **Development**: localhost:8000 (Django), localhost:3000 (React)
- **Virtual Environment**: Python venv
- **Package Management**: pip (Python), npm (JavaScript)

## 3.13 Ethical Considerations

### 3.13.1 Data Privacy

- User data stored securely in MySQL with proper authentication
- Firebase security rules enforced for Firestore
- HTTPS/TLS encryption for all API communications
- Token-based authentication with 24-hour TTL

### 3.13.2 User Consent

- Users informed about location data collection
- Permission requests with clear explanations
- Graceful handling of denied permissions
- Option to send alerts without location data

### 3.13.3 Data Retention

- Alert data retained for analytics and improvement
- Personal identifiable information (PII) minimized
- Compliance with data protection regulations

## 3.14 Validation and Testing

### 3.14.1 Unit Testing

- Django REST API endpoint testing
- Flutter widget testing
- Model prediction validation

### 3.14.2 Integration Testing

- End-to-end alert flow testing
- Authentication integration testing
- Database integrity checks

### 3.14.3 User Acceptance Testing

- Beta testing with sample users
- Usability feedback collection
- Performance validation under load

## 3.15 Limitations

### 3.15.1 Dataset Limitations

- Small sample size (< 100 alerts) may lead to overfitting
- Limited temporal coverage
- Potential class imbalance in alert types

### 3.15.2 Model Limitations

- Random Forest may not capture complex temporal patterns
- Feature engineering dependent on domain knowledge
- Perfect accuracy (1.0) indicates potential overfitting or data leakage

### 3.15.3 System Limitations

- Requires internet connectivity for real-time alerts
- GPS accuracy dependent on device hardware
- Offline queuing limited by device storage

## 3.16 Summary

This methodology chapter outlined the comprehensive approach used to develop, implement, and evaluate the Emergency Alert System. The research employed design science methodology with quantitative analysis, utilizing Flutter for mobile development, Django for backend services, and machine learning models for predictive analytics. The system architecture follows a three-tier client-server model with dual authentication, supporting 22 distinct alert types. Data preprocessing, feature engineering, and model evaluation followed established best practices, with cross-validation employed to ensure robust performance assessment. The next chapter presents the results and findings from implementing this methodology.

---

**End of Chapter 3**
