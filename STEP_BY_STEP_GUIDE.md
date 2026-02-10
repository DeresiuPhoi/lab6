# STEP-BY-STEP LAB EXECUTION GUIDE
## Lab 6: Spark ML Pipeline on Amazon EMR

---

## 📋 PREREQUISITES

Before you begin, ensure you have:
- [ ] AWS Academy Learner Lab access
- [ ] Kaggle account (free) for dataset download
- [ ] SSH client installed (Terminal on Mac/Linux, PuTTY on Windows)
- [ ] Screenshot tool ready (Snipping Tool, Screenshot app, etc.)
- [ ] Text editor for code review
- [ ] 3-4 hours of time allocated

---

## 📦 PHASE 1: PREPARATION (30 minutes)

### Step 1: Download Dataset from Kaggle

**Time: 5 minutes**

1. Go to https://www.kaggle.com/datasets/shrutimechlearn/churn-modelling
2. Create a Kaggle account if you don't have one (free)
3. Click the **"Download"** button
4. Extract the ZIP file if downloaded as archive
5. Verify you have: `Churn_Modelling.csv` (approximately 2-3 MB)
6. Check the file:
   ```bash
   # On Mac/Linux:
   head Churn_Modelling.csv
   wc -l Churn_Modelling.csv  # Should show ~10,001 lines
   
   # On Windows (PowerShell):
   Get-Content Churn_Modelling.csv -Head 5
   ```

### Step 2: Download Lab Code Files

**Time: 5 minutes**

1. Create a folder on your computer: `lab6-churn-prediction`
2. Download these files from the provided package:
   - `churn_pipeline.py`
   - `experiment_feature_ablation.py`
   - `experiment_model_comparison.py`
   - `README.md`
   - `QUICK_REFERENCE.md`
3. Place all files in the `lab6-churn-prediction` folder
4. Move `Churn_Modelling.csv` to the same folder

Your folder structure should look like:
```
lab6-churn-prediction/
├── churn_pipeline.py
├── experiment_feature_ablation.py
├── experiment_model_comparison.py
├── Churn_Modelling.csv
├── README.md
└── QUICK_REFERENCE.md
```

### Step 3: Start AWS Academy Lab

**Time: 5 minutes**

1. Log in to **AWS Academy**
2. Navigate to your **Learner Lab**
3. Click **"Start Lab"** button
4. Wait for the indicator to turn **GREEN** (usually 2-3 minutes)
5. Click **"AWS"** button to open AWS Management Console
6. You're now in the AWS Console

**📸 SCREENSHOT CHECKPOINT 1:**
Take a screenshot of AWS Academy showing lab is running (green indicator)

---

## 🖥️ PHASE 2: EMR CLUSTER SETUP (30 minutes)

### Step 4: Create EMR Cluster

**Time: 5 minutes (plus 10-15 minute wait for cluster startup)**

1. In AWS Console, search for **"EMR"** in the search bar
2. Click **"Amazon EMR"**
3. Click **"Create cluster"** button
4. Configure the cluster with these settings:

**General Configuration:**
- **Cluster name:** `churn-prediction-cluster`
- **EMR release:** Select latest `emr-6.x.x` version

**Software configuration:**
- Click "Amazon EMR release label" dropdown
- Ensure selected: `Hadoop`, `Spark`
- Leave other applications unchecked

**Hardware configuration:**
- **Instance type:** `m4.large` (IMPORTANT: Use this type to avoid termination)
- **Number of instances:** 
  - Primary: `1`
  - Core: `2`
  - Task: `0`

**Security and access:**
- **EC2 key pair:** Select `vockey`
- **IAM roles:**
  - Service role: `EMR_DefaultRole`
  - Instance profile: `EMR_EC2_DefaultRole`

**Cluster logs (OPTIONAL - uncheck if issues):**
- If you encounter S3 bucket creation issues:
  - Expand "Cluster logs"
  - **Uncheck** "Publish cluster-specific logs to Amazon S3"

5. Click **"Create cluster"** at the bottom

**📸 SCREENSHOT CHECKPOINT 2:**
Take a screenshot of the cluster configuration page showing all settings

6. **WAIT** for cluster to start (Status: "Starting" → "Waiting")
   - This takes **10-15 minutes**
   - Status will show "Waiting" when ready
   - Refresh the page periodically to check status

**📸 SCREENSHOT CHECKPOINT 3:**
Take a screenshot when cluster status shows "Waiting" (ready state)

### Step 5: Download SSH Key

**Time: 2 minutes**

1. In AWS Academy Learner Lab page, click **"AWS Details"**
2. Click **"Download PEM"** to download `labsuser.pem`
3. Rename it to `vockey.pem` for consistency
4. Move to your `lab6-churn-prediction` folder
5. Set proper permissions:

   **On Mac/Linux:**
   ```bash
   cd lab6-churn-prediction
   chmod 400 vockey.pem
   ```

   **On Windows:**
   - Right-click `vockey.pem` → Properties → Security
   - Remove all users except yourself with Read permission

### Step 6: Get Master Node DNS

**Time: 1 minute**

1. In EMR Console, click on your cluster name
2. Find **"Master public DNS"** in the Summary tab
3. Copy this DNS address (looks like: `ec2-XX-XXX-XXX-XXX.compute-1.amazonaws.com`)
4. Save it in a text file - you'll need it frequently

**Example:**
```
ec2-54-123-45-67.compute-1.amazonaws.com
```

### Step 7: Test SSH Connection

**Time: 2 minutes**

**On Mac/Linux:**
```bash
cd lab6-churn-prediction
ssh -i vockey.pem hadoop@ec2-XX-XXX-XXX-XXX.compute-1.amazonaws.com
```

**On Windows (using PuTTY):**
1. Convert `vockey.pem` to `.ppk` using PuTTYgen
2. Use PuTTY with:
   - Host: `hadoop@ec2-XX-XXX-XXX-XXX.compute-1.amazonaws.com`
   - Auth: Browse to `.ppk` file

**If successful, you'll see:**
```
[hadoop@ip-XXX-XX-XX-XX ~]$
```

**Verify Spark installation:**
```bash
spark-submit --version
```

**Expected output:**
```
Welcome to
      ____              __
     / __/__  ___ _____/ /__
    _\ \/ _ \/ _ `/ __/  '_/
   /___/ .__/\_,_/_/ /_/\_\   version 3.x.x
```

**📸 SCREENSHOT CHECKPOINT 4:**
Take a screenshot showing successful SSH connection and Spark version

**Exit SSH for now:**
```bash
exit
```

---

## 📤 PHASE 3: DATA UPLOAD (10 minutes)

### Step 8: Upload Dataset to EMR

**Time: 3 minutes**

**From your local machine (in lab6-churn-prediction folder):**

**On Mac/Linux:**
```bash
scp -i vockey.pem Churn_Modelling.csv hadoop@ec2-XX-XXX-XXX-XXX.compute-1.amazonaws.com:/home/hadoop/
```

**On Windows (using PSCP from PuTTY suite):**
```cmd
pscp -i vockey.ppk Churn_Modelling.csv hadoop@ec2-XX-XXX-XXX-XXX.compute-1.amazonaws.com:/home/hadoop/
```

**Or use WinSCP (GUI tool) on Windows:**
1. Install WinSCP
2. Connect using:
   - Host: `ec2-XX-XXX-XXX-XXX.compute-1.amazonaws.com`
   - User: `hadoop`
   - Private key: `vockey.ppk`
3. Drag and drop `Churn_Modelling.csv` to `/home/hadoop/`

### Step 9: Upload Python Scripts

**Time: 2 minutes**

**Upload all Python scripts:**

```bash
# On Mac/Linux:
scp -i vockey.pem churn_pipeline.py hadoop@ec2-XX-XXX-XXX-XXX.compute-1.amazonaws.com:/home/hadoop/
scp -i vockey.pem experiment_feature_ablation.py hadoop@ec2-XX-XXX-XXX-XXX.compute-1.amazonaws.com:/home/hadoop/
scp -i vockey.pem experiment_model_comparison.py hadoop@ec2-XX-XXX-XXX-XXX.compute-1.amazonaws.com:/home/hadoop/

# On Windows (PSCP):
pscp -i vockey.ppk *.py hadoop@ec2-XX-XXX-XXX-XXX.compute-1.amazonaws.com:/home/hadoop/
```

### Step 10: Load Data into HDFS

**Time: 3 minutes**

SSH back into the master node:
```bash
ssh -i vockey.pem hadoop@ec2-XX-XXX-XXX-XXX.compute-1.amazonaws.com
```

**Create HDFS directory:**
```bash
hdfs dfs -mkdir -p /user/hadoop/churn_input
```

**Upload CSV to HDFS:**
```bash
hdfs dfs -put Churn_Modelling.csv /user/hadoop/churn_input/
```

**Verify upload:**
```bash
# List files
hdfs dfs -ls /user/hadoop/churn_input

# Check file size
hdfs dfs -du -h /user/hadoop/churn_input

# Preview first 5 lines
hdfs dfs -cat /user/hadoop/churn_input/Churn_Modelling.csv | head -5

# Count total lines
hdfs dfs -cat /user/hadoop/churn_input/Churn_Modelling.csv | wc -l
```

**Expected output:**
```
Found 1 items
-rw-r--r--   1 hadoop hdfsadmingroup    2.X M 2026-XX-XX XX:XX /user/hadoop/churn_input/Churn_Modelling.csv

RowNumber,CustomerId,Surname,CreditScore,Geography,Gender,Age,Tenure,Balance,...
1,15634602,Hargrave,619,France,Female,42,2,0.00,1,1,1,101348.88,1
2,15647311,Hill,608,Spain,Female,41,1,83807.86,1,0,1,112542.58,0
...
```

**📸 SCREENSHOT CHECKPOINT 5:**
Take a screenshot showing HDFS listing and data preview

---

## 🚀 PHASE 4: RUN MAIN PIPELINE (20 minutes)

### Step 11: Review Pipeline Code

**Time: 5 minutes**

**On EMR master node:**
```bash
# View the code
cat churn_pipeline.py | less

# Or use a text editor
nano churn_pipeline.py
# Press Ctrl+X to exit
```

**Key sections to review:**
1. Data loading from HDFS
2. StringIndexer for Geography and Gender
3. OneHotEncoder
4. VectorAssembler
5. StandardScaler
6. LogisticRegression
7. Pipeline definition
8. Model training and evaluation

### Step 12: Submit Spark Job

**Time: 2 minutes to submit + 10-15 minutes execution**

**Run the main pipeline:**
```bash
spark-submit \
  --master yarn \
  --deploy-mode client \
  --num-executors 2 \
  --executor-memory 2g \
  --executor-cores 2 \
  churn_pipeline.py
```

**📸 SCREENSHOT CHECKPOINT 6:**
Take a screenshot right after submission showing:
- The spark-submit command
- Initial startup messages
- Spark Application ID

**What you'll see:**
```
================================================================================
SPARK ML PIPELINE - CUSTOMER CHURN PREDICTION
================================================================================

[1/7] Loading data from HDFS...
Total records: 10000

Schema:
...

[2/7] Setting up categorical encoding...
[3/7] Setting up feature vector assembly...
...
```

### Step 13: Monitor Job in YARN UI

**Time: During job execution**

**While job is running:**

1. Open a browser on your local machine
2. Go to: `http://ec2-XX-XXX-XXX-XXX.compute-1.amazonaws.com:8088`
   - Replace with your master public DNS
3. Click on your running application
4. Observe:
   - Application status
   - Number of executors
   - Memory allocated
   - Progress

**📸 SCREENSHOT CHECKPOINT 7:**
Take a screenshot of YARN UI showing:
- Running application
- Application details
- Executor information

**Alternative if port 8088 blocked:**
```bash
# Use SSH tunnel (from local machine):
ssh -i vockey.pem -L 8088:localhost:8088 hadoop@ec2-XX-XXX-XXX-XXX.compute-1.amazonaws.com

# Then access: http://localhost:8088
```

### Step 14: Collect Pipeline Results

**Time: 2 minutes**

**When job completes, you'll see output like:**
```
================================================================================
MODEL EVALUATION RESULTS - LOGISTIC REGRESSION
================================================================================
Accuracy:  0.8123
Precision: 0.8089
Recall:    0.8123
F1 Score:  0.8095
AUC-ROC:   0.7856
================================================================================

Confusion Matrix:
+------+----------+-----+
|Exited|prediction|count|
+------+----------+-----+
|     0|       0.0| 1580|
|     0|       1.0|  107|
|     1|       0.0|  268|
|     1|       1.0|   45|
+------+----------+-----+
```

**📸 SCREENSHOT CHECKPOINT 8:**
Take a screenshot of complete output showing:
- All stages completion messages
- Final evaluation metrics
- Confusion matrix
- Sample predictions

**Save output to file (optional):**
```bash
# Re-run with output redirection
spark-submit \
  --master yarn \
  --deploy-mode client \
  --num-executors 2 \
  --executor-memory 2g \
  churn_pipeline.py > pipeline_output.log 2>&1

# View saved output
cat pipeline_output.log
```

**Record your metrics in the lab report template:**
- Accuracy: _______
- Precision: _______
- Recall: _______
- F1 Score: _______
- AUC-ROC: _______
- Training Time: _______ seconds

---

## 🧪 PHASE 5: RUN EXPERIMENT (30 minutes)

### Step 15: Choose Your Experiment

**Choose ONE of the following:**

**Option A: Feature Ablation** (Recommended - easier to analyze)
- Compares model WITH vs WITHOUT categorical features
- Shows importance of Geography and Gender

**Option B: Model Comparison**
- Compares Logistic Regression vs Random Forest
- Shows trade-offs between different algorithms

### Step 16A: Feature Ablation Experiment

**Time: 15 minutes**

**Run the experiment:**
```bash
spark-submit \
  --master yarn \
  --deploy-mode client \
  --num-executors 2 \
  --executor-memory 2g \
  experiment_feature_ablation.py
```

**What you'll see:**
```
================================================================================
FEATURE ABLATION EXPERIMENT
Comparing performance WITH and WITHOUT categorical features
================================================================================

EXPERIMENT: WITH Categorical Features (Geography + Gender)
Results:
  Accuracy:       0.8123
  F1 Score:       0.8095
  AUC-ROC:        0.7856
  Training Time:  15.32 seconds

EXPERIMENT: WITHOUT Categorical Features (Numerical Only)
Results:
  Accuracy:       0.7892
  F1 Score:       0.7801
  AUC-ROC:        0.7502
  Training Time:  12.98 seconds

COMPARISON SUMMARY
Metric               With Categorical     Without Categorical  Difference
--------------------------------------------------------------------------------
Accuracy             0.8123               0.7892               +0.0231
F1 Score             0.8095               0.7801               +0.0294
AUC-ROC              0.7856               0.7502               +0.0354
Training Time (s)    15.32                12.98                +2.34

CONCLUSION:
✓ Categorical features IMPROVE model performance
  Geography and Gender provide valuable predictive signals
```

**📸 SCREENSHOT CHECKPOINT 9:**
Take a screenshot of the complete experiment results showing comparison table

**Record results in lab report:**
- Accuracy WITH categorical: _______
- Accuracy WITHOUT categorical: _______
- Difference: _______
- Your analysis: [Write 150-250 words]

### Step 16B: Model Comparison Experiment

**Time: 20 minutes**

**Run the experiment:**
```bash
spark-submit \
  --master yarn \
  --deploy-mode client \
  --num-executors 2 \
  --executor-memory 2g \
  experiment_model_comparison.py
```

**What you'll see:**
```
================================================================================
MODEL COMPARISON EXPERIMENT
Logistic Regression vs Random Forest Classifier
================================================================================

MODEL: Logistic Regression
Training Logistic Regression...
Training completed in 15.23 seconds

Evaluation Results:
  Accuracy:        0.8123
  Precision:       0.8089
  Recall:          0.8123
  F1 Score:        0.8095
  AUC-ROC:         0.7856

MODEL: Random Forest
Training Random Forest...
Training completed in 45.67 seconds

Evaluation Results:
  Accuracy:        0.8356
  Precision:       0.8298
  Recall:          0.8356
  F1 Score:        0.8312
  AUC-ROC:         0.8234

COMPARISON SUMMARY
Metric               Logistic Regression      Random Forest            Difference
----------------------------------------------------------------------------------
Accuracy             0.8123                   0.8356                   +0.0233
Precision            0.8089                   0.8298                   +0.0209
Recall               0.8123                   0.8356                   +0.0233
F1 Score             0.8095                   0.8312                   +0.0217
AUC-ROC              0.7856                   0.8234                   +0.0378
Training Time (s)    15.23                    45.67                    +30.44

RECOMMENDATION:
→ Use Random Forest for better predictive performance
  (accepts longer training time for improved accuracy)
```

**📸 SCREENSHOT CHECKPOINT 10:**
Take a screenshot of the complete experiment results showing comparison

**Record results in lab report:**
- LR Accuracy: _______
- RF Accuracy: _______
- LR Training Time: _______
- RF Training Time: _______
- Your analysis: [Write 150-250 words]

---

## 📊 PHASE 6: ADDITIONAL SCREENSHOTS (10 minutes)

### Step 17: Capture Spark UI Details

**Time: 5 minutes**

**Access Spark UI (while a job is running or recently completed):**
```
http://ec2-XX-XXX-XXX-XXX.compute-1.amazonaws.com:4040
```

**Or use SSH tunnel if blocked:**
```bash
ssh -i vockey.pem -L 4040:localhost:4040 hadoop@ec2-XX-XXX-XXX-XXX.compute-1.amazonaws.com
# Then access: http://localhost:4040
```

**Navigate to:**
1. **Jobs tab** - See all completed jobs
2. **Stages tab** - See stage details and DAG visualization
3. **Executors tab** - See executor statistics

**📸 SCREENSHOT CHECKPOINT 11:**
Take a screenshot of Spark UI showing:
- Stage details with task distribution
- DAG visualization
- Executor information

### Step 18: Check HDFS Reports

**Time: 2 minutes**

```bash
# HDFS cluster report
hdfs dfsadmin -report

# Disk usage
hdfs dfs -du -h /user/hadoop
```

**📸 SCREENSHOT CHECKPOINT 12 (Optional):**
Take a screenshot showing HDFS status

---

## 📝 PHASE 7: COMPLETE LAB REPORT (60-90 minutes)

### Step 19: Fill Out Report Template

**Time: 60-90 minutes**

1. Open `LAB_REPORT_TEMPLATE.md` in a text editor
2. Fill in all sections with your information:
   - Replace `[YOUR NAME]` with your actual name
   - Replace `[X.XX%]` placeholders with your actual metrics
   - Write analysis sections (150-250 words each)
   - Describe challenges you faced and solutions

3. Insert all screenshots in order:
   - Screenshot 1: AWS Academy lab running
   - Screenshot 2: EMR cluster configuration
   - Screenshot 3: EMR cluster running (status: Waiting)
   - Screenshot 4: SSH connection + Spark version
   - Screenshot 5: HDFS file listing
   - Screenshot 6: Spark job submission
   - Screenshot 7: YARN UI
   - Screenshot 8: Pipeline results
   - Screenshot 9/10: Experiment results
   - Screenshot 11: Spark UI details
   - Screenshot 12: Optional challenge/solution

### Step 20: Convert to Word Document

**Time: 10 minutes**

**Option A: Using Pandoc (if installed)**
```bash
pandoc LAB_REPORT_TEMPLATE.md -o Lab6_Report_YourName.docx
```

**Option B: Copy-Paste into Word**
1. Open Microsoft Word
2. Create new document
3. Copy content from template
4. Format as needed (headings, tables)
5. Insert screenshots in appropriate placeholders
6. Adjust formatting for professional appearance

**Option C: Use Online Converter**
1. Use https://pandoc.org/try/ or similar
2. Upload markdown file
3. Convert to DOCX
4. Download and add screenshots

### Step 21: Upload Code to GitHub

**Time: 10 minutes**

1. Create new GitHub repository: `lab6-churn-prediction-emr`
2. Upload files:
   - `churn_pipeline.py`
   - `experiment_feature_ablation.py`
   - `experiment_model_comparison.py`
   - `README.md`
   - `QUICK_REFERENCE.md`
3. Add repository URL to your lab report
4. Make repository public or give instructor access

---

## 🧹 PHASE 8: CLEANUP (5 minutes)

### Step 22: Save Your Work

**Time: 2 minutes**

**Before terminating cluster, save any additional files:**
```bash
# Download logs if needed
scp -i vockey.pem hadoop@ec2-XX-XXX-XXX-XXX.compute-1.amazonaws.com:~/pipeline_output.log ./

# Download any other files
scp -i vockey.pem hadoop@ec2-XX-XXX-XXX-XXX.compute-1.amazonaws.com:~/*.log ./
```

### Step 23: Terminate EMR Cluster

**Time: 2 minutes**

**IMPORTANT: Terminate cluster to avoid charges!**

1. Go to AWS EMR Console
2. Select your cluster
3. Click **"Terminate"** button
4. Confirm termination
5. Wait for status to show "Terminated"

**📸 SCREENSHOT CHECKPOINT 13 (Optional):**
Take a screenshot showing cluster terminated

### Step 24: Stop AWS Academy Lab

**Time: 1 minute**

1. Return to AWS Academy Learner Lab page
2. Click **"End Lab"** button
3. Confirm to stop the lab
4. Wait for indicator to turn RED

---

## ✅ FINAL CHECKLIST

Before submission, verify you have:

### Report Content
- [ ] All sections filled out with actual data (no placeholders)
- [ ] All 10-12 screenshots inserted
- [ ] Analysis sections completed (150-250 words each)
- [ ] Metrics recorded from your actual runs
- [ ] Experiment analysis written
- [ ] Challenges and solutions described
- [ ] References cited
- [ ] Name and student ID on cover page

### Code Repository
- [ ] GitHub repository created
- [ ] All Python scripts uploaded
- [ ] README.md included
- [ ] Repository URL in report
- [ ] Repository accessible (public or shared)

### Screenshots Quality
- [ ] All screenshots are clear and readable
- [ ] Screenshots show relevant information
- [ ] Screenshots are properly labeled
- [ ] Terminal text is legible
- [ ] Metrics are visible in screenshots

### Technical Verification
- [ ] Main pipeline ran successfully
- [ ] Experiment completed
- [ ] All metrics collected
- [ ] HDFS verified
- [ ] YARN UI accessed
- [ ] EMR cluster terminated

---

## 📧 SUBMISSION

### What to Submit

1. **Lab Report (Word/PDF)**
   - File name: `Lab6_Report_YourName.docx` or `.pdf`
   - Size: Approximately 15-25 pages with screenshots
   - Format: Professional, well-formatted

2. **Code Repository Link**
   - Include in report
   - Also submit separately if required

### Where to Submit

- [Follow your instructor's submission instructions]
- Upload to course LMS/portal
- Email to instructor (if required)
- Submit both report and repository link

---

## 🎯 GRADING RUBRIC SELF-CHECK

Review against the lab requirements:

| Criterion | Points | Your Score | Notes |
|-----------|--------|------------|-------|
| EMR cluster correctly created | 10 | ___/10 | Did you configure m4.large with 2 core nodes? |
| Correct Spark ML pipeline | 20 | ___/20 | All 7 stages implemented? |
| Distributed execution on EMR | 30 | ___/30 | Job ran on YARN with multiple executors? |
| Experiment | 20 | ___/20 | Complete comparison with analysis? |
| Explanation | 10 | ___/10 | Clear analysis of results? |
| Code repository | 10 | ___/10 | Clean, documented code? |
| **TOTAL** | **100** | ___/100 | |

---

## 💡 TIPS FOR SUCCESS

### Technical Tips
1. **Take screenshots as you go** - Don't wait until the end
2. **Save terminal output** - Use `> output.log 2>&1` to save all output
3. **Test incrementally** - Don't run everything at once
4. **Monitor resources** - Keep YARN UI open during execution
5. **Document errors** - Write down any issues you encounter

### Report Writing Tips
1. **Be specific** - Use actual numbers, not vague descriptions
2. **Explain why** - Don't just describe what happened, explain why
3. **Compare critically** - Analyze trade-offs in your experiment
4. **Professional tone** - Write formally but clearly
5. **Proofread** - Check for typos and formatting issues

### Time Management
- **Don't rush** - Allocate full 3-4 hours
- **Start early** - Don't wait until deadline
- **Budget time** - Spend most time on analysis, not just execution
- **Ask questions** - Use instructor/TA office hours if stuck

---

## 🆘 NEED HELP?

### If You Get Stuck

1. **Check TROUBLESHOOTING.md** - Common issues and solutions
2. **Review QUICK_REFERENCE.md** - All commands in one place
3. **Consult lab manual** - Re-read relevant sections
4. **Search error messages** - Google the specific error
5. **Ask instructor/TA** - Don't suffer in silence

### Common "Stuck Points"

- **Cluster won't create**: Use m4.large, uncheck S3 logging
- **Can't SSH**: Check key permissions (chmod 400)
- **HDFS upload fails**: Verify you're in hadoop user
- **Job fails**: Check HDFS path in code
- **Out of memory**: Reduce executors or increase memory

---

## 🎓 LEARNING OUTCOMES

By completing this lab, you should be able to:

✓ Configure and manage EMR clusters on AWS  
✓ Upload and manage data in HDFS  
✓ Build end-to-end Spark ML pipelines  
✓ Use Spark transformers for feature engineering  
✓ Submit and monitor distributed Spark jobs  
✓ Evaluate machine learning models at scale  
✓ Compare different ML approaches experimentally  
✓ Analyze distributed processing performance  
✓ Document technical work professionally  

---

## 📚 ADDITIONAL RESOURCES

- Apache Spark ML Guide: https://spark.apache.org/docs/latest/ml-guide.html
- AWS EMR Best Practices: https://docs.aws.amazon.com/emr/latest/ManagementGuide/emr-plan.html
- PySpark API: https://spark.apache.org/docs/latest/api/python/
- YARN Architecture: https://hadoop.apache.org/docs/current/hadoop-yarn/hadoop-yarn-site/YARN.html

---

**Good luck with your lab! 🚀**
