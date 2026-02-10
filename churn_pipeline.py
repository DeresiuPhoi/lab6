"""
Spark ML Pipeline for Bank Customer Churn Prediction
Lab 6 - Distributed Computing
"""

from pyspark.sql import SparkSession
from pyspark.ml import Pipeline
from pyspark.ml.feature import (
    StringIndexer, OneHotEncoder, VectorAssembler, StandardScaler
)
from pyspark.ml.classification import LogisticRegression, RandomForestClassifier
from pyspark.ml.evaluation import MulticlassClassificationEvaluator, BinaryClassificationEvaluator

def main():
    # Initialize Spark Session
    spark = SparkSession.builder \
        .appName("CustomerChurnPipeline") \
        .getOrCreate()
    
    print("=" * 80)
    print("SPARK ML PIPELINE - CUSTOMER CHURN PREDICTION")
    print("=" * 80)
    
    # 1. DATA LOADING
    print("\n[1/7] Loading data from HDFS...")
    data = spark.read.csv(
        "hdfs:///user/hadoop/churn_input/Churn_Modelling.csv",
        header=True,
        inferSchema=True
    )
    
    print(f"Total records: {data.count()}")
    print("\nSchema:")
    data.printSchema()
    
    print("\nFirst 5 rows:")
    data.show(5)
    
    # Check class distribution
    print("\nChurn distribution:")
    data.groupBy("Exited").count().show()
    
    # Split data into train and test
    train_data, test_data = data.randomSplit([0.8, 0.2], seed=42)
    print(f"\nTraining set: {train_data.count()} records")
    print(f"Test set: {test_data.count()} records")
    
    # 2. CATEGORICAL ENCODING
    print("\n[2/7] Setting up categorical encoding...")
    geo_indexer = StringIndexer(
        inputCol="Geography", 
        outputCol="GeographyIndex",
        handleInvalid="keep"
    )
    
    gender_indexer = StringIndexer(
        inputCol="Gender", 
        outputCol="GenderIndex",
        handleInvalid="keep"
    )
    
    encoder = OneHotEncoder(
        inputCols=["GeographyIndex", "GenderIndex"],
        outputCols=["GeographyVec", "GenderVec"]
    )
    
    # 3. FEATURE VECTOR ASSEMBLY
    print("\n[3/7] Setting up feature vector assembly...")
    assembler = VectorAssembler(
        inputCols=[
            "CreditScore", "Age", "Tenure", "Balance",
            "NumOfProducts", "EstimatedSalary",
            "GeographyVec", "GenderVec"
        ],
        outputCol="features"
    )
    
    # 4. FEATURE SCALING
    print("\n[4/7] Setting up feature scaling...")
    scaler = StandardScaler(
        inputCol="features",
        outputCol="scaledFeatures",
        withStd=True,
        withMean=False
    )
    
    # 5. MODEL TRAINING
    print("\n[5/7] Setting up Logistic Regression model...")
    lr = LogisticRegression(
        labelCol="Exited",
        featuresCol="scaledFeatures",
        maxIter=10
    )
    
    # Create ML Pipeline
    pipeline = Pipeline(stages=[
        geo_indexer,
        gender_indexer,
        encoder,
        assembler,
        scaler,
        lr
    ])
    
    print("\nTraining pipeline on training data...")
    model = pipeline.fit(train_data)
    print("Model training completed!")
    
    # 6. PREDICTION
    print("\n[6/7] Making predictions on test data...")
    predictions = model.transform(test_data)
    
    print("\nSample predictions:")
    predictions.select(
        "Exited", "prediction", "probability", "rawPrediction"
    ).show(10, truncate=False)
    
    # 7. EVALUATION
    print("\n[7/7] Evaluating model performance...")
    
    # Accuracy
    accuracy_evaluator = MulticlassClassificationEvaluator(
        labelCol="Exited",
        predictionCol="prediction",
        metricName="accuracy"
    )
    accuracy = accuracy_evaluator.evaluate(predictions)
    
    # Precision
    precision_evaluator = MulticlassClassificationEvaluator(
        labelCol="Exited",
        predictionCol="prediction",
        metricName="weightedPrecision"
    )
    precision = precision_evaluator.evaluate(predictions)
    
    # Recall
    recall_evaluator = MulticlassClassificationEvaluator(
        labelCol="Exited",
        predictionCol="prediction",
        metricName="weightedRecall"
    )
    recall = recall_evaluator.evaluate(predictions)
    
    # F1 Score
    f1_evaluator = MulticlassClassificationEvaluator(
        labelCol="Exited",
        predictionCol="prediction",
        metricName="f1"
    )
    f1 = f1_evaluator.evaluate(predictions)
    
    # AUC-ROC
    auc_evaluator = BinaryClassificationEvaluator(
        labelCol="Exited",
        rawPredictionCol="rawPrediction",
        metricName="areaUnderROC"
    )
    auc = auc_evaluator.evaluate(predictions)
    
    print("\n" + "=" * 80)
    print("MODEL EVALUATION RESULTS - LOGISTIC REGRESSION")
    print("=" * 80)
    print(f"Accuracy:  {accuracy:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall:    {recall:.4f}")
    print(f"F1 Score:  {f1:.4f}")
    print(f"AUC-ROC:   {auc:.4f}")
    print("=" * 80)
    
    # Confusion Matrix
    print("\nConfusion Matrix:")
    predictions.groupBy("Exited", "prediction").count().show()
    
    spark.stop()

if __name__ == "__main__":
    main()
