# SCREENSHOT CAPTURE GUIDE
## What to Capture and When

This guide shows you exactly what to capture in each screenshot for your lab report.

---

## 📸 SCREENSHOT 1: AWS Academy Lab Running

**When to take:** After starting your AWS Academy lab

**What to show:**
- AWS Academy Learner Lab interface
- Green "Lab" indicator showing lab is running
- Timer showing remaining time
- AWS button visible

**Where to capture:**
- Full browser window showing AWS Academy

**Why needed:**
Proves you successfully started the AWS lab environment

**Tips:**
- Make sure green indicator is clearly visible
- Crop out any personal information if needed

---

## 📸 SCREENSHOT 2: EMR Cluster Configuration

**When to take:** While creating EMR cluster, before clicking "Create cluster"

**What to show:**
- Cluster name: "churn-prediction-cluster"
- Instance type: m4.large
- Number of instances: Primary: 1, Core: 2
- Applications: Hadoop, Spark selected
- EC2 key pair: vockey
- IAM roles: EMR_DefaultRole, EMR_EC2_DefaultRole

**Where to capture:**
- EMR cluster creation page
- Scroll to capture multiple sections if needed (or take 2 screenshots)

**Why needed:**
Documents correct cluster configuration

**Tips:**
- Capture before clicking "Create cluster"
- If page is long, take 2 screenshots: one for hardware, one for security
- Make sure all settings are visible

---

## 📸 SCREENSHOT 3: EMR Cluster Running

**When to take:** After cluster status changes to "Waiting" (ready)

**What to show:**
- Cluster name and status: "Waiting"
- Master public DNS
- Cluster ID
- Start time
- Hardware summary (instances)
- Applications running (Hadoop, Spark)

**Where to capture:**
- EMR Console → Clusters → Your cluster → Summary tab

**Why needed:**
Proves cluster is successfully running and ready for work

**Tips:**
- Wait until status is "Waiting" (not "Starting")
- Full cluster summary page
- Make sure Master public DNS is visible

---

## 📸 SCREENSHOT 4: SSH Connection and Spark Verification

**When to take:** After successfully connecting via SSH and running spark-submit --version

**What to show:**
```
$ ssh -i vockey.pem hadoop@ec2-XX-XXX-XXX-XXX.compute-1.amazonaws.com
[hadoop@ip-XXX-XX-XX-XX ~]$ spark-submit --version
Welcome to
      ____              __
     / __/__  ___ _____/ /__
    _\ \/ _ \/ _ `/ __/  '_/
   /___/ .__/\_,_/_/ /_/\_\   version 3.x.x
      /_/

Using Scala version 2.12.x
...
```

**Where to capture:**
- Terminal window showing SSH login and spark-submit --version output

**Why needed:**
Confirms successful connection to cluster and Spark availability

**Tips:**
- Include the full spark-submit --version output
- Make sure hostname is visible in prompt
- Terminal text should be readable

---

## 📸 SCREENSHOT 5: HDFS File Upload

**When to take:** After uploading dataset to HDFS and verifying

**What to show:**
```
[hadoop@ip-XXX-XX-XX-XX ~]$ hdfs dfs -ls /user/hadoop/churn_input
Found 1 items
-rw-r--r--   1 hadoop hdfsadmingroup    2.X M 2026-XX-XX XX:XX /user/hadoop/churn_input/Churn_Modelling.csv

[hadoop@ip-XXX-XX-XX-XX ~]$ hdfs dfs -cat /user/hadoop/churn_input/Churn_Modelling.csv | head -5
RowNumber,CustomerId,Surname,CreditScore,Geography,Gender,Age,Tenure,Balance,...
1,15634602,Hargrave,619,France,Female,42,2,0.00,1,1,1,101348.88,1
2,15647311,Hill,608,Spain,Female,41,1,83807.86,1,0,1,112542.58,0
...
```

**Where to capture:**
- Terminal showing hdfs dfs -ls and hdfs dfs -cat commands with output

**Why needed:**
Proves dataset was successfully uploaded to HDFS

**Tips:**
- Include both listing and preview
- Show file size
- Preview should show CSV header

---

## 📸 SCREENSHOT 6: Spark Job Submission

**When to take:** Immediately after running spark-submit command

**What to show:**
```
[hadoop@ip-XXX-XX-XX-XX ~]$ spark-submit \
  --master yarn \
  --deploy-mode client \
  --num-executors 2 \
  --executor-memory 2g \
  churn_pipeline.py

... Spark startup messages ...
26/02/10 10:15:23 INFO SparkContext: Submitted application: CustomerChurnPipeline
26/02/10 10:15:23 INFO YarnScheduler: Adding task set 0.0 with 2 tasks
================================================================================
SPARK ML PIPELINE - CUSTOMER CHURN PREDICTION
================================================================================
[1/7] Loading data from HDFS...
```

**Where to capture:**
- Terminal showing spark-submit command and initial output

**Why needed:**
Documents job submission and start of execution

**Tips:**
- Capture the full spark-submit command
- Include first few lines of application output
- Application ID should be visible if possible

---

## 📸 SCREENSHOT 7: YARN Resource Manager UI

**When to take:** While Spark job is running

**What to show:**
- Application list showing your running application
- Application ID
- Application name: "CustomerChurnPipeline"
- State: RUNNING
- Tracking UI link
- Number of allocated containers/executors

**Where to capture:**
- Browser: http://<master-dns>:8088
- YARN ResourceManager main page showing applications

**Why needed:**
Shows distributed execution on YARN cluster

**Tips:**
- Capture while job is actually running
- Click on your application for detailed view
- Take additional screenshot of application detail page

**Optional 7b: YARN Application Details**
- Click on your application
- Show detailed resource allocation
- Executors and memory used

---

## 📸 SCREENSHOT 8: Baseline Model Output

**When to take:** After main pipeline completes successfully

**What to show:**
```
[7/7] Evaluating model performance...

================================================================================
MODEL EVALUATION RESULTS - LOGISTIC REGRESSION
================================================================================
Accuracy:  0.8123
Precision: 0.8089
Recall:    0.8123
F1 Score:  0.8095
AUC-ROC:   0.7856
================================================================================

Sample predictions:
+------+----------+--------------------+
|Exited|prediction|         probability|
+------+----------+--------------------+
|     0|       0.0|[0.6234, 0.3766]|
|     1|       1.0|[0.2123, 0.7877]|
...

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

**Where to capture:**
- Terminal showing complete evaluation results

**Why needed:**
Documents baseline model performance - the main deliverable

**Tips:**
- Scroll to show all metrics
- Include sample predictions
- Include confusion matrix
- Make sure all numbers are visible and readable

---

## 📸 SCREENSHOT 9: Feature Ablation Results

**When to take:** After feature ablation experiment completes

**(Only needed if you chose Feature Ablation experiment)**

**What to show:**
```
================================================================================
COMPARISON SUMMARY
================================================================================

Metric               With Categorical     Without Categorical  Difference
--------------------------------------------------------------------------------
Accuracy             0.8123               0.7892               +0.0231
F1 Score             0.8095               0.7801               +0.0294
AUC-ROC              0.7856               0.7502               +0.0354
Training Time (s)    15.32                12.98                +2.34

================================================================================
CONCLUSION:
✓ Categorical features IMPROVE model performance
  Geography and Gender provide valuable predictive signals
================================================================================
```

**Where to capture:**
- Terminal showing comparison summary

**Why needed:**
Shows experiment results comparing feature sets

**Tips:**
- Capture the complete comparison table
- Include the conclusion section
- Make sure all metrics are visible

---

## 📸 SCREENSHOT 10: Model Comparison Results

**When to take:** After model comparison experiment completes

**(Only needed if you chose Model Comparison experiment)**

**What to show:**
```
================================================================================
COMPARISON SUMMARY
================================================================================

Metric               Logistic Regression  Random Forest        Difference
--------------------------------------------------------------------------------
Accuracy             0.8123               0.8356               +0.0233
Precision            0.8089               0.8298               +0.0209
Recall               0.8123               0.8356               +0.0233
F1 Score             0.8095               0.8312               +0.0217
AUC-ROC              0.7856               0.8234               +0.0378
Training Time (s)    15.23                45.67                +30.44

RECOMMENDATION:
→ Use Random Forest for better predictive performance
  (accepts longer training time for improved accuracy)
================================================================================
```

**Where to capture:**
- Terminal showing comparison between both models

**Why needed:**
Shows experiment results comparing algorithms

**Tips:**
- Capture complete comparison table
- Include recommendation section
- Show metrics for both models clearly

---

## 📸 SCREENSHOT 11: Spark UI Stage Details

**When to take:** While job is running or immediately after completion

**What to show:**
Option A - Stages view:
- List of completed stages
- Stage descriptions
- Number of tasks per stage
- Duration of each stage

Option B - DAG Visualization:
- Visual representation of job stages
- Dependencies between stages
- Stage execution timeline

Option C - Executors view:
- List of active executors
- Memory usage per executor
- Tasks completed per executor

**Where to capture:**
- Browser: http://<master-dns>:4040
- Spark UI → Stages tab or Executors tab

**Why needed:**
Demonstrates understanding of distributed processing

**Tips:**
- Access within 30 minutes of job completion
- Capture the most informative view
- Ensure text is readable

---

## 📸 SCREENSHOT 12 (Optional): Challenges/Solutions

**When to take:** When encountering and solving an issue

**What to show:**
- Error message or problem
- Solution applied
- Successful result after fix

**Examples:**
- HDFS permission error → chmod command → successful upload
- Memory error → adjusted executor memory → successful execution
- Connection timeout → SSH tunnel setup → successful access

**Where to capture:**
- Terminal or browser showing the issue and resolution

**Why needed:**
Documents problem-solving skills and challenges overcome

**Tips:**
- Only include if you actually encountered issues
- Show both problem and solution
- Can be multiple screenshots

---

## 📸 SCREENSHOT 13 (Optional): Cluster Terminated

**When to take:** After terminating EMR cluster

**What to show:**
- EMR console showing cluster status: "Terminated"
- Termination timestamp

**Where to capture:**
- EMR Console cluster list or detail page

**Why needed:**
Proves responsible resource cleanup (optional)

**Tips:**
- Take before closing AWS console
- Shows you didn't leave cluster running

---

## 🎨 SCREENSHOT QUALITY CHECKLIST

Before including screenshots in your report:

### Resolution and Clarity
- [ ] Screenshot is high resolution (not blurry)
- [ ] Text is readable when zoomed to 100%
- [ ] Terminal font is legible
- [ ] No critical information is cut off

### Content
- [ ] Shows exactly what's required
- [ ] Contains no sensitive information (passwords, keys)
- [ ] Timestamp is visible if relevant
- [ ] All required metrics/values are visible

### Presentation
- [ ] Properly cropped (no excessive white space)
- [ ] Oriented correctly (not sideways)
- [ ] Named clearly (screenshot1.png, screenshot2.png, etc.)
- [ ] Placed in correct section of report

### Technical
- [ ] File format: PNG or JPG
- [ ] File size: Reasonable (<5MB each)
- [ ] Embedded properly in document
- [ ] Not distorted or stretched

---

## 📝 INSERTING SCREENSHOTS IN REPORT

### In Microsoft Word:

1. **Place cursor** where screenshot should go
2. **Insert → Pictures → From File**
3. **Select your screenshot file**
4. **Resize if needed** (right-click → Size and Position)
5. **Add caption** (References → Insert Caption)
   - Example: "Figure 1: EMR Cluster Configuration"

### In Markdown (for GitHub):

```markdown
**Screenshot 1: EMR Cluster Running**

![EMR Cluster](screenshots/screenshot1.png)

*Figure 1: EMR cluster showing "Waiting" status with 3 nodes*
```

### Tips:
- **Consistent sizing**: Make similar screenshots the same width
- **Add captions**: Brief description under each screenshot
- **Reference in text**: "As shown in Figure 1, the cluster..."
- **Organize**: Create a "screenshots" folder

---

## 🗂️ ORGANIZING YOUR SCREENSHOTS

### Recommended Folder Structure:

```
lab6-churn-prediction/
├── screenshots/
│   ├── 01_aws_academy_running.png
│   ├── 02_emr_configuration.png
│   ├── 03_emr_cluster_running.png
│   ├── 04_ssh_connection.png
│   ├── 05_hdfs_upload.png
│   ├── 06_spark_submission.png
│   ├── 07_yarn_ui.png
│   ├── 07b_yarn_details.png (optional)
│   ├── 08_baseline_results.png
│   ├── 09_experiment_results.png
│   ├── 11_spark_ui_stages.png
│   └── 12_challenge_solution.png (optional)
├── churn_pipeline.py
├── experiment_feature_ablation.py
├── Lab6_Report_YourName.docx
└── README.md
```

### File Naming Convention:
- Use numbers to match screenshot order
- Descriptive names
- Lowercase with underscores
- PNG format preferred

---

## ⏰ SCREENSHOT TIMELINE

Here's when to take each screenshot during the lab:

| Time | Phase | Screenshots |
|------|-------|-------------|
| 0:00 | Start | 1: AWS Academy running |
| 0:10 | EMR Setup | 2: Cluster configuration |
| 0:25 | Cluster Ready | 3: Cluster running |
| 0:30 | Connection | 4: SSH + Spark version |
| 0:40 | Data Upload | 5: HDFS verification |
| 1:00 | Pipeline Run | 6: Job submission |
| 1:05 | Monitoring | 7: YARN UI |
| 1:15 | Results | 8: Baseline output |
| 1:30 | Experiment | 9 or 10: Experiment results |
| 1:35 | Advanced | 11: Spark UI details |
| Any time | Issues | 12: Challenges (if any) |

---

## 🔍 SCREENSHOT REVIEW CHECKLIST

Before finalizing your report, review each screenshot:

**For Each Screenshot:**
- [ ] Correct screenshot for this section?
- [ ] All required information visible?
- [ ] Good quality and readable?
- [ ] Properly sized in document?
- [ ] Caption added?
- [ ] Referenced in text?

**Overall:**
- [ ] 10-12 screenshots total
- [ ] In correct order
- [ ] Consistent formatting
- [ ] Professional appearance
- [ ] No duplicate or redundant screenshots
- [ ] All placeholders replaced

---

## 💡 PRO TIPS

1. **Take extras**: Capture more than needed, select best ones later
2. **Full screen**: Use full terminal/browser window for clarity
3. **Zoom appropriately**: Make text readable but don't waste space
4. **Timestamp**: Terminal timestamps help prove work is yours
5. **Clean desktop**: Hide unrelated windows/tabs
6. **Test readability**: Zoom to 100% and ensure text is readable
7. **Consistent style**: Use same terminal theme throughout
8. **Annotate if helpful**: Add arrows or highlights (optional)

---

## 🚫 COMMON MISTAKES TO AVOID

❌ Screenshot is blurry or low resolution  
❌ Critical information cut off at edges  
❌ Terminal text too small to read  
❌ Screenshot shows error but no context  
❌ Multiple browser tabs visible (distracting)  
❌ Personal information visible (passwords, keys)  
❌ Screenshots out of order in report  
❌ No captions or descriptions  
❌ Inconsistent sizing  
❌ Wrong screenshot in wrong section  

---

**Remember**: Good screenshots are clear, relevant, and tell the story of your lab work!
