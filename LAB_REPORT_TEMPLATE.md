# LAB 6 REPORT: Spark ML Pipeline on Amazon EMR
## Customer Churn Prediction

---

**Course:** Distributed Computing  
**Lab Number:** 6  
**Student Name:** [YOUR NAME HERE]  
**Student ID:** [YOUR ID HERE]  
**Date:** [DATE]  
**Submission Type:** Written Report  

---

## TABLE OF CONTENTS

1. Executive Summary
2. Lab Objectives
3. Setup and Configuration
4. Dataset Description
5. ML Pipeline Implementation
6. Experiment and Results
7. Performance Analysis
8. Challenges and Solutions
9. Conclusion
10. Appendix: Code Repository

---

## 1. EXECUTIVE SUMMARY

[Write a brief 150-200 word summary of what you accomplished in this lab]

**Key Achievements:**
- Successfully deployed EMR cluster with [X] nodes
- Implemented complete Spark ML pipeline with 7 stages
- Achieved [X]% accuracy on customer churn prediction
- Completed [Feature Ablation / Model Comparison] experiment
- Demonstrated distributed ML processing capabilities

**Main Findings:**
- [Finding 1 from your experiment]
- [Finding 2 from your experiment]
- [Finding 3 from your results]

---

## 2. LAB OBJECTIVES

This lab demonstrates the implementation of an end-to-end machine learning pipeline using Apache Spark on Amazon EMR. The specific objectives were:

1. **Build Spark ML Pipeline**: Create a complete pipeline with data loading, feature engineering, model training, and evaluation
2. **Distributed Feature Engineering**: Use Spark transformers (StringIndexer, OneHotEncoder, VectorAssembler, StandardScaler) to process features at scale
3. **Model Training at Scale**: Train logistic regression model on distributed dataset
4. **Job Submission**: Submit and monitor Spark jobs on YARN-managed EMR cluster
5. **Performance Experimentation**: Compare different approaches (feature ablation or model comparison)

---

## 3. SETUP AND CONFIGURATION

### 3.1 EMR Cluster Configuration

**Cluster Details:**

| Parameter | Value |
|-----------|-------|
| Cluster Name | [Your cluster name] |
| EMR Release | emr-[version] |
| Master Instance Type | m4.large |
| Core Instance Type | m4.large |
| Number of Core Nodes | 2 |
| Applications | Hadoop 3.x, Spark 3.x |
| EC2 Key Pair | vockey |
| IAM Service Role | EMR_DefaultRole |
| IAM Instance Profile | EMR_EC2_DefaultRole |

### 3.2 Cluster Creation Screenshots

**Screenshot 1: AWS EMR Console - Cluster Configuration**

```
[PLACEHOLDER: INSERT SCREENSHOT]
Screenshot should show:
- EMR cluster configuration page
- Instance types selected (m4.large)
- Number of nodes (1 master + 2 core)
- Applications selected (Hadoop, Spark)
```

**Screenshot 2: EMR Cluster Running**

```
[PLACEHOLDER: INSERT SCREENSHOT]
Screenshot should show:
- Cluster status: "Waiting" (ready state)
- Master public DNS
- Start time and running duration
- Hardware configuration summary
```

### 3.3 SSH Connection

**Commands Used:**
```bash
# Set permissions on key file
chmod 400 vockey.pem

# Connect to master node
ssh -i vockey.pem hadoop@ec2-XX-XXX-XXX-XXX.compute-1.amazonaws.com

# Verify Spark installation
spark-submit --version
```

**Screenshot 3: SSH Connection and Spark Verification**

```
[PLACEHOLDER: INSERT SCREENSHOT]
Screenshot should show:
- Successful SSH connection to master node
- Output of spark-submit --version command
- Spark version and Scala version displayed
```

---

## 4. DATASET DESCRIPTION

### 4.1 Dataset Overview

**Dataset:** Bank Customer Churn Dataset  
**Source:** Kaggle (https://www.kaggle.com/datasets/shrutimechlearn/churn-modelling)  
**Total Records:** ~10,000 customers  
**Target Variable:** Exited (0 = No churn, 1 = Churned)

### 4.2 Feature Description

**Categorical Features:**

| Feature | Description | Values |
|---------|-------------|--------|
| Geography | Customer's country | France, Germany, Spain |
| Gender | Customer's gender | Male, Female |

**Numerical Features:**

| Feature | Description | Range/Unit |
|---------|-------------|------------|
| CreditScore | Credit score | 300-850 |
| Age | Customer age | 18-92 years |
| Tenure | Years with bank | 0-10 years |
| Balance | Account balance | 0-250,000 |
| NumOfProducts | Number of products | 1-4 |
| EstimatedSalary | Annual salary | 0-200,000 |

### 4.3 Dataset Upload to HDFS

**Commands Used:**
```bash
# Upload file to EMR master node
scp -i vockey.pem Churn_Modelling.csv hadoop@<master-dns>:/home/hadoop/

# Create HDFS directory
hdfs dfs -mkdir -p /user/hadoop/churn_input

# Upload to HDFS
hdfs dfs -put Churn_Modelling.csv /user/hadoop/churn_input/

# Verify upload
hdfs dfs -ls /user/hadoop/churn_input
hdfs dfs -cat /user/hadoop/churn_input/Churn_Modelling.csv | head -5
```

**Screenshot 4: HDFS File Upload**

```
[PLACEHOLDER: INSERT SCREENSHOT]
Screenshot should show:
- hdfs dfs -ls command output showing the uploaded file
- File size and timestamp
- Preview of first few lines using hdfs dfs -cat
```

### 4.4 Data Exploration

**Sample Data Preview:**

```
[PLACEHOLDER: INSERT YOUR DATA PREVIEW]
Example:
RowNumber,CustomerId,Surname,CreditScore,Geography,Gender,Age,Tenure,Balance,...
1,15634602,Hargrave,619,France,Female,42,2,0.00,1,1,1,101348.88,1
2,15647311,Hill,608,Spain,Female,41,1,83807.86,1,0,1,112542.58,0
...
```

**Class Distribution:**

| Class | Count | Percentage |
|-------|-------|------------|
| No Churn (0) | [X] | [Y]% |
| Churn (1) | [X] | [Y]% |

---

## 5. ML PIPELINE IMPLEMENTATION

### 5.1 Pipeline Architecture

The Spark ML pipeline consists of 7 sequential stages:

```
1. Data Loading
   ↓
2. Categorical Encoding (StringIndexer)
   ↓
3. One-Hot Encoding (OneHotEncoder)
   ↓
4. Feature Assembly (VectorAssembler)
   ↓
5. Feature Scaling (StandardScaler)
   ↓
6. Model Training (LogisticRegression)
   ↓
7. Prediction & Evaluation
```

### 5.2 Pipeline Code Overview

**Key Components:**

```python
# Stage 1: String Indexing for categorical features
geo_indexer = StringIndexer(inputCol="Geography", outputCol="GeographyIndex")
gender_indexer = StringIndexer(inputCol="Gender", outputCol="GenderIndex")

# Stage 2: One-Hot Encoding
encoder = OneHotEncoder(
    inputCols=["GeographyIndex", "GenderIndex"],
    outputCols=["GeographyVec", "GenderVec"]
)

# Stage 3: Feature Assembly
assembler = VectorAssembler(
    inputCols=["CreditScore", "Age", "Tenure", "Balance",
               "NumOfProducts", "EstimatedSalary",
               "GeographyVec", "GenderVec"],
    outputCol="features"
)

# Stage 4: Feature Scaling
scaler = StandardScaler(inputCol="features", outputCol="scaledFeatures")

# Stage 5: Logistic Regression
lr = LogisticRegression(labelCol="Exited", featuresCol="scaledFeatures")

# Complete Pipeline
pipeline = Pipeline(stages=[geo_indexer, gender_indexer, encoder, 
                           assembler, scaler, lr])
```

### 5.3 Spark Job Submission

**Command Used:**
```bash
spark-submit \
  --master yarn \
  --deploy-mode client \
  --num-executors 2 \
  --executor-memory 2g \
  --executor-cores 2 \
  churn_pipeline.py
```

**Screenshot 5: Spark Job Submission**

```
[PLACEHOLDER: INSERT SCREENSHOT]
Screenshot should show:
- Terminal with spark-submit command
- Initial job startup messages
- Spark application ID
```

### 5.4 Job Execution Monitoring

**Screenshot 6: YARN Resource Manager UI**

```
[PLACEHOLDER: INSERT SCREENSHOT]
Screenshot should show:
- YARN UI (http://<master-dns>:8088)
- Running application with status
- Application ID, user, start time
- Number of executors and memory allocated
```

**Screenshot 7: Spark Application Details**

```
[PLACEHOLDER: INSERT SCREENSHOT]
Screenshot should show:
- Detailed application view from YARN
- Stages completed/running
- Tasks per stage
- Executor information
```

---

## 6. EXPERIMENT AND RESULTS

### 6.1 Baseline Model Results

**Model:** Logistic Regression  
**Features:** All features (numerical + categorical)  
**Training/Test Split:** 80/20

**Performance Metrics:**

| Metric | Value |
|--------|-------|
| Accuracy | [X.XX%] |
| Precision | [X.XX%] |
| Recall | [X.XX%] |
| F1 Score | [X.XX] |
| AUC-ROC | [X.XX] |
| Training Time | [X.X seconds] |

**Screenshot 8: Baseline Model Output**

```
[PLACEHOLDER: INSERT SCREENSHOT]
Screenshot should show:
- Model evaluation results printed to console
- All metrics displayed
- Sample predictions
- Confusion matrix
```

**Confusion Matrix:**

|  | Predicted: No Churn | Predicted: Churn |
|--|---------------------|------------------|
| **Actual: No Churn** | [TP] | [FP] |
| **Actual: Churn** | [FN] | [TN] |

### 6.2 Experiment: [CHOOSE ONE]

**[Option A: Feature Ablation Experiment]**

OR

**[Option B: Model Comparison Experiment]**

---

#### 6.2.A Feature Ablation Experiment

**Objective:** Determine the impact of categorical features (Geography and Gender) on model performance.

**Methodology:**
1. **Experiment 1:** Train model WITH categorical features (Geography + Gender)
2. **Experiment 2:** Train model WITHOUT categorical features (numerical only)
3. Compare accuracy, F1 score, AUC-ROC, and training time

**Results:**

| Metric | With Categorical | Without Categorical | Difference |
|--------|------------------|---------------------|------------|
| Accuracy | [X.XX%] | [Y.YY%] | [±Z.ZZ%] |
| F1 Score | [X.XX] | [Y.YY] | [±Z.ZZ] |
| AUC-ROC | [X.XX] | [Y.YY] | [±Z.ZZ] |
| Training Time | [X.X sec] | [Y.Y sec] | [±Z.Z sec] |

**Screenshot 9: Feature Ablation Results**

```
[PLACEHOLDER: INSERT SCREENSHOT]
Screenshot should show:
- Comparison table from experiment output
- Both model results side by side
- Performance differences highlighted
```

**Analysis:**

[Write 150-250 words analyzing your findings. Include:]
- Did categorical features improve performance? By how much?
- Which metric showed the biggest difference?
- What does this tell us about customer geography and gender as churn predictors?
- Was there a trade-off in training time?
- Business implications: Should these features be included in production?

**Example:**
"The experiment revealed that categorical features significantly improve model performance. Including Geography and Gender increased accuracy by 3.2% (from 78.9% to 82.1%) and improved AUC-ROC by 0.08 points. This suggests that customer location and demographics are important churn predictors. Geography showed particularly strong predictive power, likely because churn rates vary by country due to different competitive landscapes and banking regulations. The training time increased by only 2.3 seconds, which is acceptable given the performance gain. For production deployment, these features should definitely be included."

---

#### 6.2.B Model Comparison Experiment

**Objective:** Compare the performance of Logistic Regression versus Random Forest Classifier.

**Methodology:**
1. **Model 1:** Logistic Regression (linear classifier)
2. **Model 2:** Random Forest (ensemble, non-linear classifier)
3. Use identical feature sets and train/test splits
4. Compare accuracy, training time, and interpretability

**Model Configurations:**

| Parameter | Logistic Regression | Random Forest |
|-----------|---------------------|---------------|
| Max Iterations | 10 | N/A |
| Number of Trees | N/A | 20 |
| Max Depth | N/A | 5 |
| Features | All (scaled) | All (unscaled) |

**Results:**

| Metric | Logistic Regression | Random Forest | Difference |
|--------|---------------------|---------------|------------|
| Accuracy | [X.XX%] | [Y.YY%] | [±Z.ZZ%] |
| Precision | [X.XX%] | [Y.YY%] | [±Z.ZZ%] |
| Recall | [X.XX%] | [Y.YY%] | [±Z.ZZ%] |
| F1 Score | [X.XX] | [Y.YY] | [±Z.ZZ] |
| AUC-ROC | [X.XX] | [Y.YY] | [±Z.ZZ] |
| Training Time | [X.X sec] | [Y.Y sec] | [±Z.Z sec] |

**Screenshot 10: Model Comparison Results**

```
[PLACEHOLDER: INSERT SCREENSHOT]
Screenshot should show:
- Comparison summary from experiment output
- Both models' metrics displayed
- Performance differences calculated
```

**Analysis:**

[Write 150-250 words analyzing your findings. Include:]
- Which model performed better overall?
- What are the trade-offs between the two models?
- How significant was the training time difference?
- Which model would you recommend for production and why?
- What are the interpretability implications?

**Example:**
"Random Forest outperformed Logistic Regression with 83.5% accuracy versus 81.2%, a 2.3% improvement. The ensemble model also achieved higher AUC-ROC (0.82 vs 0.79), indicating better discrimination between churners and non-churners. However, Random Forest took 3x longer to train (45 seconds vs 15 seconds). For production deployment, I would recommend Random Forest despite the longer training time, because: (1) the accuracy improvement is significant for business value, (2) training is a one-time cost that can be done offline, and (3) prediction time is similar for both models. The main drawback is reduced interpretability—Logistic Regression coefficients clearly show feature importance, while Random Forest's decision-making is more opaque."

---

## 7. PERFORMANCE ANALYSIS

### 7.1 Distributed Processing Benefits

**Execution Breakdown:**

| Stage | Description | Duration | Parallelization |
|-------|-------------|----------|-----------------|
| Data Loading | Read CSV from HDFS | [X sec] | Distributed across partitions |
| Feature Encoding | String indexing + OHE | [X sec] | Parallel transformation |
| Feature Assembly | Vector creation | [X sec] | Parallel per row |
| Scaling | StandardScaler fit/transform | [X sec] | Distributed computation |
| Model Training | Logistic Regression | [X sec] | Distributed gradient calculation |
| Prediction | Transform test set | [X sec] | Parallel prediction |

**Screenshot 11: Spark UI - Stage Details**

```
[PLACEHOLDER: INSERT SCREENSHOT]
Screenshot should show:
- Spark UI with stage breakdown
- Task distribution across executors
- Timeline visualization
- Shuffle read/write metrics
```

### 7.2 Scalability Discussion

**Current Setup Performance:**
- Dataset size: ~10,000 records
- Processing time: [X] seconds total
- Cluster: 2 executors with 2GB memory each

**Estimated Scalability:**

| Dataset Size | Estimated Time | Notes |
|--------------|----------------|-------|
| 10,000 | [X sec] | Actual (current) |
| 100,000 | [~X sec] | Linear scaling expected |
| 1,000,000 | [~X sec] | May need more executors |
| 10,000,000 | [~X sec] | Requires cluster expansion |

**Analysis:**
[Discuss how the distributed architecture enables scalability. Mention that the same code works on larger datasets by simply adding more nodes.]

---

## 8. CHALLENGES AND SOLUTIONS

### 8.1 Challenge 1: [Describe a challenge you faced]

**Problem:**
[Describe the issue - e.g., EMR cluster creation failed, HDFS upload errors, job submission issues, etc.]

**Error Message/Symptom:**
```
[Include the actual error message or symptom you encountered]
```

**Solution:**
[Explain how you resolved it - include specific commands or configuration changes]

**Screenshot 12: [Challenge/Solution]**
```
[PLACEHOLDER: OPTIONAL SCREENSHOT]
Screenshot showing the error or the solution
```

### 8.2 Challenge 2: [Another challenge]

**Problem:**
[Describe the issue]

**Solution:**
[Explain the resolution]

### 8.3 Challenge 3: [Optional third challenge]

**Problem:**
[Describe the issue]

**Solution:**
[Explain the resolution]

---

## 9. CONCLUSION

### 9.1 Summary of Achievements

In this lab, I successfully:

1. **Infrastructure Setup**: Deployed a 3-node EMR cluster on AWS with Hadoop and Spark
2. **Data Pipeline**: Uploaded 10,000 customer records to HDFS and verified data integrity
3. **ML Pipeline**: Implemented a complete 7-stage Spark ML pipeline including:
   - Categorical encoding (StringIndexer + OneHotEncoder)
   - Feature assembly and scaling
   - Logistic Regression training
   - Model evaluation with multiple metrics
4. **Distributed Execution**: Successfully submitted and monitored Spark jobs on YARN
5. **Experimentation**: Conducted [feature ablation / model comparison] experiment demonstrating [key finding]

### 9.2 Key Learnings

**Technical Skills:**
- Gained hands-on experience with EMR cluster configuration and management
- Learned Spark ML Pipeline abstraction for reproducible workflows
- Understanding of distributed feature engineering and model training
- Experience with YARN resource management and job monitoring

**Machine Learning Insights:**
- [Key insight 1 from your experiment - e.g., "Categorical features are essential for churn prediction"]
- [Key insight 2 - e.g., "Feature scaling significantly impacts model convergence"]
- [Key insight 3 - e.g., "Distributed processing enables real-time model updates"]

**Distributed Computing Concepts:**
- Benefits of data partitioning for parallel processing
- Trade-offs between number of executors and memory allocation
- Importance of data locality in distributed systems
- Scalability advantages of Spark for ML workloads

### 9.3 Business Value

The customer churn prediction model developed in this lab provides significant business value:

1. **Proactive Retention**: Identify at-risk customers before they leave (accuracy: [X]%)
2. **Resource Optimization**: Focus retention efforts on high-probability churners
3. **Revenue Protection**: Early intervention can prevent revenue loss
4. **Scalability**: Pipeline can process millions of customers daily
5. **Actionable Insights**: Geography and [other features] are key churn drivers

**Estimated Business Impact:**
- If the bank has 1 million customers with 20% churn rate (200,000 potential churners)
- Model identifies [X]% correctly ([Y] customers)
- With [Z]% successful retention through intervention
- Average customer lifetime value of $[amount]
- Potential annual revenue protection: $[calculation]

### 9.4 Future Improvements

For production deployment, I would recommend:

1. **Model Enhancements**:
   - Implement cross-validation for robust performance estimates
   - Add hyperparameter tuning using ParamGridBuilder
   - Try gradient boosting (XGBoost, LightGBM) for improved accuracy
   - Feature engineering: interaction terms, polynomial features

2. **Pipeline Improvements**:
   - Add data quality checks and validation
   - Implement missing value imputation
   - Create separate pipelines for model training vs. scoring
   - Version control for models using MLflow

3. **Infrastructure Optimization**:
   - Auto-scaling cluster based on workload
   - Use spot instances for cost reduction
   - Implement caching for frequently accessed data
   - Set up monitoring and alerting (CloudWatch)

4. **Deployment Strategy**:
   - Real-time scoring API using Spark Streaming
   - Batch prediction jobs scheduled daily
   - A/B testing framework for model comparison
   - Model monitoring for performance drift

---

## 10. APPENDIX: CODE REPOSITORY

### 10.1 Repository Structure

```
churn-prediction-emr/
├── README.md                           # Setup and usage instructions
├── churn_pipeline.py                   # Main ML pipeline script
├── experiment_feature_ablation.py      # Feature ablation experiment
├── experiment_model_comparison.py      # Model comparison experiment
├── QUICK_REFERENCE.md                  # Command reference
└── TROUBLESHOOTING.md                  # Common issues and solutions
```

### 10.2 GitHub Repository

**Repository URL:** [YOUR GITHUB URL HERE]

**README Contents:**
- Quick start guide
- Dataset download instructions
- EMR setup steps
- Spark submit commands
- Expected output

### 10.3 Main Pipeline Code (Key Sections)

**Data Loading:**
```python
data = spark.read.csv(
    "hdfs:///user/hadoop/churn_input/Churn_Modelling.csv",
    header=True,
    inferSchema=True
)
train_data, test_data = data.randomSplit([0.8, 0.2], seed=42)
```

**Pipeline Definition:**
```python
pipeline = Pipeline(stages=[
    geo_indexer,      # Geography: String → Index
    gender_indexer,   # Gender: String → Index
    encoder,          # Indices → One-Hot Vectors
    assembler,        # All features → Single vector
    scaler,           # Normalization
    lr                # Logistic Regression
])
```

**Model Training & Evaluation:**
```python
model = pipeline.fit(train_data)
predictions = model.transform(test_data)
accuracy = evaluator.evaluate(predictions)
```

### 10.4 Spark Submit Command

**Full Command:**
```bash
spark-submit \
  --master yarn \
  --deploy-mode client \
  --num-executors 2 \
  --executor-memory 2g \
  --executor-cores 2 \
  --driver-memory 1g \
  churn_pipeline.py
```

### 10.5 Complete Code Files

[Note: Complete code files are available in the GitHub repository linked above]

**Files included:**
- `churn_pipeline.py` (135 lines)
- `experiment_feature_ablation.py` (180 lines)
- `experiment_model_comparison.py` (210 lines)

---

## REFERENCES

1. Apache Spark ML Guide: https://spark.apache.org/docs/latest/ml-guide.html
2. KDNuggets Tutorial: "Implementing Machine Learning Pipelines with Apache Spark"
   https://www.kdnuggets.com/implementing-machine-learning-pipelines-with-apache-spark
3. AWS EMR Documentation: https://docs.aws.amazon.com/emr/
4. Bank Customer Churn Dataset: https://www.kaggle.com/datasets/shrutimechlearn/churn-modelling
5. PySpark ML API Reference: https://spark.apache.org/docs/latest/api/python/reference/pyspark.ml.html

---

## DECLARATION

I declare that this lab report is my own work and all sources have been appropriately cited.

**Signature:** ___________________  
**Date:** ___________________

---

**END OF REPORT**

---

## SCREENSHOT CHECKLIST

Before submission, ensure you have included all required screenshots:

- [ ] Screenshot 1: EMR Cluster Configuration
- [ ] Screenshot 2: EMR Cluster Running
- [ ] Screenshot 3: SSH Connection and Spark Verification
- [ ] Screenshot 4: HDFS File Upload
- [ ] Screenshot 5: Spark Job Submission
- [ ] Screenshot 6: YARN Resource Manager UI
- [ ] Screenshot 7: Spark Application Details
- [ ] Screenshot 8: Baseline Model Output
- [ ] Screenshot 9/10: Experiment Results
- [ ] Screenshot 11: Spark UI Stage Details
- [ ] Screenshot 12: Optional (Challenge/Solution)

**Total Screenshots Required: 10-12**
