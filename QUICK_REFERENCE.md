# Quick Command Reference - Lab 6

## 🔑 SSH Access
```bash
# Connect to EMR master node
ssh -i vockey.pem hadoop@<MASTER-PUBLIC-DNS>
```

## 📤 Upload Files
```bash
# Upload dataset
scp -i vockey.pem Churn_Modelling.csv hadoop@<MASTER-PUBLIC-DNS>:/home/hadoop/

# Upload scripts
scp -i vockey.pem *.py hadoop@<MASTER-PUBLIC-DNS>:/home/hadoop/
```

## 💾 HDFS Commands
```bash
# Create directory
hdfs dfs -mkdir -p /user/hadoop/churn_input

# Upload file to HDFS
hdfs dfs -put Churn_Modelling.csv /user/hadoop/churn_input/

# List files
hdfs dfs -ls /user/hadoop/churn_input

# View file contents
hdfs dfs -cat /user/hadoop/churn_input/Churn_Modelling.csv | head -10

# Remove file (if needed)
hdfs dfs -rm /user/hadoop/churn_input/Churn_Modelling.csv

# Check disk usage
hdfs dfs -du -h /user/hadoop/churn_input
```

## 🚀 Spark Submit Commands

### Main Pipeline
```bash
spark-submit \
  --master yarn \
  --deploy-mode client \
  --num-executors 2 \
  --executor-memory 2g \
  --executor-cores 2 \
  churn_pipeline.py
```

### Feature Ablation Experiment
```bash
spark-submit \
  --master yarn \
  --deploy-mode client \
  --num-executors 2 \
  --executor-memory 2g \
  experiment_feature_ablation.py
```

### Model Comparison Experiment
```bash
spark-submit \
  --master yarn \
  --deploy-mode client \
  --num-executors 2 \
  --executor-memory 2g \
  experiment_model_comparison.py
```

### Advanced Options
```bash
# With more resources
spark-submit \
  --master yarn \
  --deploy-mode client \
  --num-executors 3 \
  --executor-memory 4g \
  --executor-cores 4 \
  --driver-memory 2g \
  churn_pipeline.py

# With specific Python version
spark-submit \
  --master yarn \
  --deploy-mode client \
  --conf spark.pyspark.python=python3 \
  churn_pipeline.py

# Save output to file
spark-submit \
  --master yarn \
  --deploy-mode client \
  churn_pipeline.py > output.log 2>&1
```

## 🔍 Monitoring Commands

### YARN Applications
```bash
# List running applications
yarn application -list

# Check specific application status
yarn application -status <application_id>

# Kill application (if needed)
yarn application -kill <application_id>

# View logs
yarn logs -applicationId <application_id>
```

### Cluster Status
```bash
# Check cluster nodes
yarn node -list

# Check HDFS status
hdfs dfsadmin -report

# Check disk usage
df -h
```

### Spark History
```bash
# View Spark history server (if configured)
# Access at: http://<MASTER-PUBLIC-DNS>:18080
```

## 🌐 Web UIs

### YARN Resource Manager
```
http://<MASTER-PUBLIC-DNS>:8088
```

### Spark UI (while job running)
```
http://<MASTER-PUBLIC-DNS>:4040
```

### HDFS NameNode
```
http://<MASTER-PUBLIC-DNS>:9870
```

## 🐛 Debugging Commands

### Check Python/Spark Versions
```bash
python3 --version
spark-submit --version
pyspark --version
```

### Test PySpark Interactively
```bash
pyspark --master yarn --deploy-mode client
```

### View Recent Logs
```bash
# Check Spark logs
tail -f /var/log/spark/*

# Check YARN logs
tail -f /var/log/hadoop-yarn/*
```

### Test HDFS Connectivity
```bash
# Simple test
hdfs dfs -ls /

# Test write
echo "test" | hdfs dfs -put - /tmp/test.txt
hdfs dfs -cat /tmp/test.txt
hdfs dfs -rm /tmp/test.txt
```

## 📊 Data Exploration

### Quick Data Check (in PySpark)
```python
# Start PySpark shell
pyspark --master yarn --deploy-mode client

# Load data
df = spark.read.csv("hdfs:///user/hadoop/churn_input/Churn_Modelling.csv", 
                    header=True, inferSchema=True)

# Show basic info
df.count()
df.printSchema()
df.describe().show()
df.show(5)

# Check for nulls
df.select([count(when(col(c).isNull(), c)).alias(c) for c in df.columns]).show()

# Exit
exit()
```

## 🧹 Cleanup Commands

### Remove HDFS Files
```bash
hdfs dfs -rm -r /user/hadoop/churn_input
```

### Remove Local Files
```bash
rm *.py *.csv *.log
```

### Terminate EMR Cluster
```
AWS Console → EMR → Select Cluster → Terminate
```

## 💡 Pro Tips

### Save Command History
```bash
# On EMR master node
history > my_commands.txt
```

### Background Job Execution
```bash
# Run in background
nohup spark-submit \
  --master yarn \
  --deploy-mode client \
  churn_pipeline.py > output.log 2>&1 &

# Check if still running
ps aux | grep spark-submit
```

### Quick Data Sample
```bash
# First 10 lines
hdfs dfs -cat /user/hadoop/churn_input/Churn_Modelling.csv | head -10

# Count lines
hdfs dfs -cat /user/hadoop/churn_input/Churn_Modelling.csv | wc -l
```

## 🎯 Demo Preparation Checklist

Before your demo:
- [ ] EMR cluster is running
- [ ] Dataset uploaded to HDFS
- [ ] All scripts tested and working
- [ ] Have at least one experiment completed
- [ ] YARN UI accessible
- [ ] Know your key findings
- [ ] Prepare 2-3 key observations

## 🚨 Emergency Fixes

### Out of Memory Error
```bash
# Increase executor memory
spark-submit --executor-memory 4g churn_pipeline.py
```

### Executor Lost Error
```bash
# Reduce number of executors
spark-submit --num-executors 1 churn_pipeline.py
```

### Permission Denied
```bash
# Check HDFS permissions
hdfs dfs -ls -R /user/hadoop

# Fix permissions if needed
hdfs dfs -chmod -R 755 /user/hadoop/churn_input
```
