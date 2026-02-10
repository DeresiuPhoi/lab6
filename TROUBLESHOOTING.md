# Troubleshooting Guide - Lab 6

## 🔧 Common Issues and Solutions

---

## 1. EMR Cluster Issues

### Issue: Cluster Creation Fails
**Symptoms:**
- Cluster shows "Terminated" status immediately
- Error: "Instance type not allowed"

**Solutions:**
```
✓ Use m4.large instance type (confirmed to work)
✓ Check instance limits in AWS Academy (only nano, micro, small, medium, large)
✓ Ensure proper IAM roles selected:
  - Service role: EMR_DefaultRole
  - Instance profile: EMR_EC2_DefaultRole
✓ Try unchecking "Publish logs to S3" if bucket creation fails
```

### Issue: Can't SSH to Master Node
**Symptoms:**
- Connection timeout
- Permission denied

**Solutions:**
```bash
# 1. Check key file permissions
chmod 400 vockey.pem

# 2. Verify you're using the correct public DNS
# Get it from: EMR Console → Cluster → Summary → Master public DNS

# 3. Ensure security group allows SSH
# Check: EC2 → Security Groups → ElasticMapReduce-master
# Inbound rule should allow TCP port 22 from your IP

# 4. Download fresh key from AWS Academy if needed
```

### Issue: Cluster Running but No Resources
**Symptoms:**
- Cluster status: "Waiting"
- But applications show 0 containers

**Solutions:**
```bash
# Check YARN resource manager
yarn node -list

# Should show 2 core nodes active
# If not, wait 5-10 more minutes for initialization
```

---

## 2. HDFS Issues

### Issue: HDFS Put Fails
**Symptoms:**
```
put: Permission denied
```

**Solutions:**
```bash
# 1. Check HDFS is running
hdfs dfsadmin -report

# 2. Create directory with proper permissions
hdfs dfs -mkdir -p /user/hadoop/churn_input
hdfs dfs -chmod 755 /user/hadoop/churn_input

# 3. Verify you're logged in as 'hadoop' user
whoami  # Should return 'hadoop'
```

### Issue: File Not Found in HDFS
**Symptoms:**
```
FileNotFoundException: hdfs:///user/hadoop/churn_input/Churn_Modelling.csv
```

**Solutions:**
```bash
# 1. Verify file exists
hdfs dfs -ls /user/hadoop/churn_input

# 2. Check exact filename (case-sensitive!)
hdfs dfs -ls /user/hadoop/churn_input/ | grep -i churn

# 3. Re-upload if needed
hdfs dfs -put Churn_Modelling.csv /user/hadoop/churn_input/

# 4. Verify with full path
hdfs dfs -cat /user/hadoop/churn_input/Churn_Modelling.csv | head -5
```

### Issue: HDFS Space Full
**Symptoms:**
```
No space left on device
```

**Solutions:**
```bash
# 1. Check disk usage
hdfs dfs -du -h /user/hadoop

# 2. Remove old files
hdfs dfs -rm -r /user/hadoop/old_data

# 3. Check HDFS capacity
hdfs dfsadmin -report
```

---

## 3. Spark Submission Issues

### Issue: spark-submit Not Found
**Symptoms:**
```
-bash: spark-submit: command not found
```

**Solutions:**
```bash
# 1. Check Spark installation
ls /usr/lib/spark

# 2. Add Spark to PATH (usually automatic on EMR)
export PATH=$PATH:/usr/lib/spark/bin

# 3. Verify installation
which spark-submit
spark-submit --version
```

### Issue: Python ModuleNotFoundError
**Symptoms:**
```
ModuleNotFoundError: No module named 'pyspark'
```

**Solutions:**
```bash
# 1. Specify Python path in spark-submit
spark-submit \
  --master yarn \
  --conf spark.pyspark.python=/usr/bin/python3 \
  churn_pipeline.py

# 2. Or install missing packages
sudo pip3 install pyspark

# 3. Check Python version
python3 --version
which python3
```

### Issue: Out of Memory Error
**Symptoms:**
```
ExecutorLostFailure: Executor lost
Java heap space
Container killed by YARN for exceeding memory limits
```

**Solutions:**
```bash
# Solution 1: Increase executor memory
spark-submit \
  --master yarn \
  --executor-memory 4g \
  --driver-memory 2g \
  churn_pipeline.py

# Solution 2: Reduce number of executors
spark-submit \
  --master yarn \
  --num-executors 1 \
  --executor-memory 4g \
  churn_pipeline.py

# Solution 3: Adjust memory overhead
spark-submit \
  --master yarn \
  --executor-memory 2g \
  --conf spark.yarn.executor.memoryOverhead=512m \
  churn_pipeline.py
```

### Issue: YARN Application Stuck
**Symptoms:**
- Job accepted but never starts
- Status: "ACCEPTED" for >5 minutes

**Solutions:**
```bash
# 1. Check YARN resources
yarn node -list
# Verify nodes are RUNNING

# 2. Check application queue
yarn application -list

# 3. Kill stuck application
yarn application -kill <application_id>

# 4. Reduce resource requirements
spark-submit \
  --master yarn \
  --num-executors 1 \
  --executor-memory 1g \
  --executor-cores 1 \
  churn_pipeline.py
```

---

## 4. Code/Script Issues

### Issue: CSV Schema Mismatch
**Symptoms:**
```
pyspark.sql.utils.AnalysisException: Column 'Exited' does not exist
```

**Solutions:**
```python
# 1. Check actual column names
data = spark.read.csv("hdfs:///user/hadoop/churn_input/Churn_Modelling.csv", 
                      header=True, inferSchema=True)
data.printSchema()
data.columns  # Print all column names

# 2. Verify header is True
data = spark.read.csv(
    "hdfs:///user/hadoop/churn_input/Churn_Modelling.csv",
    header=True,  # Must be True!
    inferSchema=True
)

# 3. Check for extra spaces in column names
data = data.toDF(*[c.strip() for c in data.columns])
```

### Issue: Pipeline Fit Fails
**Symptoms:**
```
IllegalArgumentException: Field "Geography" does not exist
```

**Solutions:**
```python
# 1. Print schema before pipeline
data.printSchema()

# 2. Verify columns exist
print("Available columns:", data.columns)
print("Expected columns:", ["Geography", "Gender", "CreditScore", ...])

# 3. Handle missing columns
required_cols = ["Geography", "Gender", "CreditScore", "Age", 
                 "Tenure", "Balance", "NumOfProducts", "EstimatedSalary", "Exited"]
missing_cols = [col for col in required_cols if col not in data.columns]
if missing_cols:
    print(f"ERROR: Missing columns: {missing_cols}")
```

### Issue: StringIndexer Fails
**Symptoms:**
```
IllegalArgumentException: Input column Geography does not exist
```

**Solutions:**
```python
# 1. Verify column exists and has correct type
data.select("Geography").show(5)
data.select("Geography").dtypes

# 2. Handle null values
from pyspark.ml.feature import StringIndexer

indexer = StringIndexer(
    inputCol="Geography",
    outputCol="GeographyIndex",
    handleInvalid="keep"  # Add this!
)

# 3. Check for case sensitivity
# Column might be "geography" not "Geography"
```

### Issue: Evaluation Fails
**Symptoms:**
```
ValueError: labelCol Exited does not exist
```

**Solutions:**
```python
# 1. Verify predictions DataFrame has required columns
predictions.printSchema()
predictions.select("Exited", "prediction").show(5)

# 2. Ensure label column wasn't dropped
predictions.columns  # Should include "Exited"

# 3. Use correct evaluator setup
from pyspark.ml.evaluation import MulticlassClassificationEvaluator

evaluator = MulticlassClassificationEvaluator(
    labelCol="Exited",        # Must match actual column
    predictionCol="prediction",
    metricName="accuracy"
)
```

---

## 5. Performance Issues

### Issue: Job Takes Too Long
**Symptoms:**
- Job running for >10 minutes
- Stuck on specific stage

**Solutions:**
```bash
# 1. Increase parallelism
spark-submit \
  --master yarn \
  --num-executors 2 \
  --executor-cores 4 \
  --executor-memory 4g \
  churn_pipeline.py

# 2. Check YARN UI for bottlenecks
# http://<master-dns>:8088
# Look for stages with many tasks

# 3. Cache intermediate data
# Add in code:
data.cache()
train_data.cache()

# 4. Reduce data for testing
# In code, add:
data = data.limit(1000)  # Use only 1000 rows for testing
```

### Issue: Too Many Shuffle Operations
**Symptoms:**
- Many shuffle stages in Spark UI
- Slow performance

**Solutions:**
```python
# 1. Repartition data appropriately
data = data.repartition(8)  # Match number of cores

# 2. Use broadcast for small DataFrames
from pyspark.sql.functions import broadcast
# result = large_df.join(broadcast(small_df), "key")

# 3. Avoid unnecessary transformations
# Cache results of expensive operations
model = pipeline.fit(train_data)
model.save("hdfs:///user/hadoop/model")  # Save for reuse
```

---

## 6. Dataset Issues

### Issue: Dataset Not Downloaded
**Symptoms:**
- Can't find Churn_Modelling.csv

**Solutions:**
```
1. Go to: https://www.kaggle.com/datasets/shrutimechlearn/churn-modelling
2. Create Kaggle account (free)
3. Click "Download" button
4. Unzip if needed
5. Verify file name is exactly: Churn_Modelling.csv
```

### Issue: Wrong Dataset Format
**Symptoms:**
```
Expected columns not found
Different number of features
```

**Solutions:**
```bash
# 1. Verify dataset locally first
head Churn_Modelling.csv
wc -l Churn_Modelling.csv  # Should be ~10001 lines (10000 + header)

# 2. Check for correct columns
# Expected: RowNumber,CustomerId,Surname,CreditScore,Geography,Gender,
#           Age,Tenure,Balance,NumOfProducts,HasCrCard,IsActiveMember,
#           EstimatedSalary,Exited

# 3. Re-download if needed from Kaggle
```

---

## 7. Network/Connectivity Issues

### Issue: Can't Access YARN UI
**Symptoms:**
- http://master-dns:8088 times out

**Solutions:**
```
1. Check security group rules:
   - EC2 → Security Groups → ElasticMapReduce-master
   - Ensure port 8088 is open from your IP

2. Use SSH tunnel instead:
   ssh -i vockey.pem -L 8088:localhost:8088 hadoop@<master-dns>
   Then access: http://localhost:8088

3. Check EMR web connection setup:
   - May need to configure FoxyProxy
   - See AWS EMR documentation for web interface access
```

### Issue: Slow File Transfer
**Symptoms:**
- scp takes very long

**Solutions:**
```bash
# 1. Use compression
scp -C -i vockey.pem Churn_Modelling.csv hadoop@<master-dns>:/home/hadoop/

# 2. Check file size
ls -lh Churn_Modelling.csv  # Should be ~2-3 MB

# 3. Use alternative upload method
# Upload to S3 first, then:
aws s3 cp s3://your-bucket/Churn_Modelling.csv .
```

---

## 8. Getting Detailed Logs

### View Spark Application Logs
```bash
# 1. Get application ID
yarn application -list

# 2. View logs
yarn logs -applicationId <application_id>

# 3. Save logs to file
yarn logs -applicationId <application_id> > spark_logs.txt

# 4. Search for errors
yarn logs -applicationId <application_id> | grep -i error
```

### View System Logs
```bash
# Spark logs
tail -100 /var/log/spark/spark-spark-org.apache.spark.deploy.master.Master-1-*.out

# YARN logs
tail -100 /var/log/hadoop-yarn/yarn-yarn-resourcemanager-*.log

# HDFS logs
tail -100 /var/log/hadoop-hdfs/hadoop-hdfs-namenode-*.log
```

---

## 9. Emergency Reset Procedures

### Reset HDFS Directory
```bash
# Remove all data
hdfs dfs -rm -r /user/hadoop/churn_input

# Recreate
hdfs dfs -mkdir -p /user/hadoop/churn_input

# Re-upload
hdfs dfs -put Churn_Modelling.csv /user/hadoop/churn_input/
```

### Kill All YARN Applications
```bash
# List all
yarn application -list

# Kill each
yarn application -kill <app_id_1>
yarn application -kill <app_id_2>
```

### Restart EMR Cluster
```
AWS Console → EMR → Select Cluster → Terminate
Then create new cluster with same configuration
```

---

## 10. Verification Checklist

Before running your pipeline, verify:

```bash
# ✓ Cluster is running
# AWS Console → EMR → Status: Waiting

# ✓ Can SSH to master
ssh -i vockey.pem hadoop@<master-dns>

# ✓ Spark is available
spark-submit --version

# ✓ Dataset in HDFS
hdfs dfs -ls /user/hadoop/churn_input

# ✓ Dataset readable
hdfs dfs -cat /user/hadoop/churn_input/Churn_Modelling.csv | head -5

# ✓ Python script on master
ls -l churn_pipeline.py

# ✓ Script has correct HDFS path
grep "hdfs://" churn_pipeline.py

# ✓ YARN has resources available
yarn node -list  # Should show RUNNING nodes
```

---

## 📞 Getting Help

If stuck after trying these solutions:

1. **Check AWS Academy Labs**
   - Lab instructions may have been updated
   - Check known issues section

2. **AWS EMR Documentation**
   - https://docs.aws.amazon.com/emr/

3. **Spark Documentation**
   - https://spark.apache.org/docs/latest/

4. **Post in Course Forum**
   - Include: error message, spark-submit command, logs
   - Describe what you've already tried

5. **Ask Instructor/TA**
   - During lab hours
   - Via email with screenshots

---

## 💡 Prevention Tips

Avoid future issues by:

1. **Test incrementally**
   ```bash
   # Don't run full pipeline immediately
   # Test each component separately first
   ```

2. **Use small data samples first**
   ```python
   # Test with subset
   data = data.limit(100)
   ```

3. **Save work frequently**
   ```bash
   # Save scripts locally
   # Document working commands
   ```

4. **Monitor resources**
   ```bash
   # Check YARN UI regularly
   # Watch for memory issues early
   ```

5. **Keep notes**
   ```bash
   # Document what works
   # Record error solutions
   ```
