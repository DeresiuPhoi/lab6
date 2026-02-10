# Lab 6: Spark ML Pipeline on Amazon EMR
## Customer Churn Prediction using Distributed Machine Learning

### 📋 Overview
This lab implements an end-to-end machine learning pipeline using Apache Spark on Amazon EMR to predict bank customer churn. The pipeline performs distributed feature engineering, model training, and evaluation at scale.

---

## 🎯 Objectives
- Build a complete Spark ML pipeline with multiple stages
- Perform distributed feature engineering using Spark transformers
- Train and evaluate ML models in a distributed environment
- Submit and monitor Spark jobs on an EMR cluster
- Compare different modeling approaches

---

## 📊 Dataset
**Bank Customer Churn Dataset** from Kaggle
- **Source**: https://www.kaggle.com/datasets/shrutimechlearn/churn-modelling
- **Size**: ~10,000 customer records
- **Target Variable**: `Exited` (0 = No churn, 1 = Churned)

### Features
**Categorical Features:**
- `Geography` - Customer's country (France, Germany, Spain)
- `Gender` - Customer's gender (Male, Female)

**Numerical Features:**
- `CreditScore` - Credit score (300-850)
- `Age` - Customer age
- `Tenure` - Years with the bank (0-10)
- `Balance` - Account balance
- `NumOfProducts` - Number of bank products (1-4)
- `EstimatedSalary` - Annual salary estimate

---

## 🚀 Quick Start Guide

### Step 1: Launch EMR Cluster

1. **Start AWS Academy Learner Lab**
   - Go to AWS Academy and start your lab
   - Wait for lab to be ready (green indicator)

2. **Create EMR Cluster**
   ```
   AWS Console → EMR → Create Cluster
   
   Configuration:
   - Cluster name: churn-prediction-cluster
   - Release: emr-6.x or later
   - Applications: Hadoop, Spark
   
   Hardware:
   - Instance type: m4.large (recommended)
   - Primary nodes: 1
   - Core nodes: 2
   
   Security:
   - EC2 key pair: vockey
   - IAM roles: 
     * Service role: EMR_DefaultRole
     * Instance profile: EMR_EC2_DefaultRole
   
   Logging (OPTIONAL):
   - Uncheck "Publish cluster-specific logs to S3" if you encounter issues
   ```

3. **Wait for cluster to start** (usually 10-15 minutes)
   - Status should show "Waiting" when ready

### Step 2: Connect to Master Node

```bash
# Download vockey.pem from AWS Academy
# Set permissions
chmod 400 vockey.pem

# SSH to master node
ssh -i vockey.pem hadoop@<MASTER-PUBLIC-DNS>

# Verify Spark installation
spark-submit --version
```

### Step 3: Upload Dataset to EMR

**On your local machine:**
```bash
# Download dataset from Kaggle first
# Then upload to EMR master node
scp -i vockey.pem Churn_Modelling.csv hadoop@<MASTER-PUBLIC-DNS>:/home/hadoop/
```

**On EMR master node:**
```bash
# Create HDFS directory
hdfs dfs -mkdir -p /user/hadoop/churn_input

# Upload to HDFS
hdfs dfs -put Churn_Modelling.csv /user/hadoop/churn_input/

# Verify upload
hdfs dfs -ls /user/hadoop/churn_input
hdfs dfs -cat /user/hadoop/churn_input/Churn_Modelling.csv | head -5
```

### Step 4: Upload Python Scripts

**On your local machine:**
```bash
# Upload main pipeline script
scp -i vockey.pem churn_pipeline.py hadoop@<MASTER-PUBLIC-DNS>:/home/hadoop/

# Upload experiment scripts
scp -i vockey.pem experiment_feature_ablation.py hadoop@<MASTER-PUBLIC-DNS>:/home/hadoop/
scp -i vockey.pem experiment_model_comparison.py hadoop@<MASTER-PUBLIC-DNS>:/home/hadoop/
```

### Step 5: Run Spark Jobs

**Main Pipeline:**
```bash
spark-submit \
  --master yarn \
  --deploy-mode client \
  --num-executors 2 \
  --executor-memory 2g \
  --executor-cores 2 \
  churn_pipeline.py
```

**Experiment - Feature Ablation:**
```bash
spark-submit \
  --master yarn \
  --deploy-mode client \
  --num-executors 2 \
  --executor-memory 2g \
  experiment_feature_ablation.py
```

**Experiment - Model Comparison:**
```bash
spark-submit \
  --master yarn \
  --deploy-mode client \
  --num-executors 2 \
  --executor-memory 2g \
  experiment_model_comparison.py
```

---

## 🔧 Pipeline Architecture

### Pipeline Stages

1. **Data Loading**
   - Read CSV from HDFS
   - Infer schema automatically
   - Split into train/test (80/20)

2. **Categorical Encoding**
   - `StringIndexer` → Convert Geography and Gender to numeric indices
   - `OneHotEncoder` → Create binary vectors for categorical features

3. **Feature Vector Assembly**
   - `VectorAssembler` → Combine all features into single vector
   - Includes: numerical features + encoded categorical features

4. **Feature Scaling**
   - `StandardScaler` → Normalize features (mean=0, std=1)
   - Improves model convergence

5. **Model Training**
   - `LogisticRegression` → Binary classification
   - Train on scaled features

6. **Prediction**
   - Transform test data through pipeline
   - Generate predictions and probabilities

7. **Evaluation**
   - Calculate metrics: Accuracy, Precision, Recall, F1, AUC-ROC
   - Display confusion matrix

---

## 📊 Monitoring Execution

### YARN Web UI
```
http://<MASTER-PUBLIC-DNS>:8088
```

**What to observe:**
- Number of executors running
- Tasks per stage
- Job progress and completion
- Memory usage
- Stage execution times

### Spark UI
```
http://<MASTER-PUBLIC-DNS>:4040
```

**Available while job is running:**
- Detailed DAG visualization
- Stage-level metrics
- Executor statistics

### CloudWatch (Optional)
- Navigate to CloudWatch in AWS Console
- Monitor CPU, memory, disk utilization
- Set up alarms for cluster health

---

## 🧪 Experiments

### Experiment 1: Feature Ablation
**Goal**: Understand the impact of categorical features

**Comparison:**
- Model WITH categorical features (Geography + Gender)
- Model WITHOUT categorical features (numerical only)

**Metrics Compared:**
- Accuracy, F1 Score, AUC-ROC
- Training time, Prediction time

**Expected Observations:**
- Categorical features should improve model performance
- Geography likely has strong predictive power (regional differences)
- May increase training time slightly

### Experiment 2: Model Comparison
**Goal**: Compare different ML algorithms

**Models:**
- Logistic Regression (linear, interpretable, fast)
- Random Forest (non-linear, ensemble, robust)

**Metrics Compared:**
- Accuracy, Precision, Recall, F1, AUC-ROC
- Training time, Prediction time

**Expected Observations:**
- Random Forest may have higher accuracy (captures non-linear patterns)
- Logistic Regression typically faster to train
- Trade-off between performance and speed

---

## 📈 Expected Results

### Baseline Model (Logistic Regression)
```
Expected Metrics:
- Accuracy: ~80-85%
- AUC-ROC: ~0.75-0.85
- Training Time: 10-30 seconds
```

### With Feature Ablation
```
With Categorical Features:
- Accuracy: ~81-86%
- Important: Geography impacts churn rates

Without Categorical Features:
- Accuracy: ~78-82%
- Slightly lower performance
```

### Model Comparison
```
Logistic Regression:
- Accuracy: ~81-85%
- Fast training
- Good interpretability

Random Forest:
- Accuracy: ~82-87%
- Slower training
- Better at capturing complex patterns
```

---

## 🐛 Troubleshooting

### Common Issues

**1. EMR Cluster Creation Fails**
```
Solution: 
- Use m4.large instance type
- Ensure LabRole has proper permissions
- Uncheck S3 logging if encountering bucket issues
```

**2. HDFS File Not Found**
```bash
# Verify file exists
hdfs dfs -ls /user/hadoop/churn_input

# Check file contents
hdfs dfs -cat /user/hadoop/churn_input/Churn_Modelling.csv | head
```

**3. Spark Job Fails**
```
Common causes:
- Wrong HDFS path in code
- Insufficient memory (increase --executor-memory)
- Incorrect schema (check CSV header)

Check logs:
yarn logs -applicationId <application_id>
```

**4. SSH Connection Issues**
```bash
# Ensure key permissions
chmod 400 vockey.pem

# Check security group allows SSH (port 22)
# Verify master node public DNS is correct
```

**5. Python Version Issues**
```bash
# Check Python version on EMR
python3 --version

# Use python3 explicitly if needed
spark-submit --conf spark.pyspark.python=python3 churn_pipeline.py
```

---

## 📝 Deliverables Checklist

### ✅ Live Demo Requirements (3-5 minutes)

**Must demonstrate:**
1. ✓ EMR cluster running (show cluster dashboard)
2. ✓ Dataset in HDFS (`hdfs dfs -ls` command)
3. ✓ Pipeline code (show `churn_pipeline.py`)
4. ✓ Spark job submission and execution
5. ✓ Evaluation metrics output
6. ✓ One experiment result with explanation

### ✅ Code Repository Contents

**Required files:**
```
churn-prediction-emr/
├── churn_pipeline.py                    # Main pipeline
├── experiment_feature_ablation.py       # Experiment 1
├── experiment_model_comparison.py       # Experiment 2
├── README.md                            # This file
└── results/                             # (Optional) Screenshots
    ├── cluster_running.png
    ├── pipeline_output.png
    └── experiment_results.png
```

---

## 🎓 Learning Outcomes

After completing this lab, you should understand:

1. **Distributed ML Pipeline Design**
   - How to chain transformers and estimators
   - Benefits of Pipeline abstraction
   - Reusability and reproducibility

2. **Spark ML Components**
   - Feature transformers (StringIndexer, OneHotEncoder, VectorAssembler)
   - Scalers (StandardScaler)
   - Estimators (LogisticRegression, RandomForest)
   - Evaluators (MulticlassClassificationEvaluator)

3. **Distributed Execution**
   - How Spark distributes ML workloads
   - YARN resource management
   - Executor and task parallelism

4. **Performance Considerations**
   - Impact of feature engineering on accuracy
   - Trade-offs between model complexity and speed
   - Scalability benefits of distributed processing

---

## 📚 Additional Resources

- [Apache Spark ML Guide](https://spark.apache.org/docs/latest/ml-guide.html)
- [KDNuggets ML Pipeline Tutorial](https://www.kdnuggets.com/implementing-machine-learning-pipelines-with-apache-spark)
- [AWS EMR Documentation](https://docs.aws.amazon.com/emr/)
- [PySpark ML API Reference](https://spark.apache.org/docs/latest/api/python/reference/pyspark.ml.html)

---

## 👥 Authors
Lab 6 - Distributed Computing Course
Individual Assignment

---

## 📄 License
Educational use only - Distributed Computing Lab Exercise
