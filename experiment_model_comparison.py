"""
Experiment: Model Comparison
Compare Logistic Regression vs Random Forest
"""

from pyspark.sql import SparkSession
from pyspark.ml import Pipeline
from pyspark.ml.feature import VectorAssembler, StandardScaler, StringIndexer, OneHotEncoder
from pyspark.ml.classification import LogisticRegression, RandomForestClassifier
from pyspark.ml.evaluation import MulticlassClassificationEvaluator, BinaryClassificationEvaluator
import time

def build_pipeline(model_type="lr", label_col="Exited"):
    """Build pipeline with specified model type"""
    # Feature engineering stages
    geo_indexer = StringIndexer(inputCol="Geography", outputCol="GeographyIndex", handleInvalid="keep")
    gender_indexer = StringIndexer(inputCol="Gender", outputCol="GenderIndex", handleInvalid="keep")
    encoder = OneHotEncoder(
        inputCols=["GeographyIndex", "GenderIndex"],
        outputCols=["GeographyVec", "GenderVec"]
    )
    
    assembler = VectorAssembler(
        inputCols=[
            "CreditScore", "Age", "Tenure", "Balance",
            "NumOfProducts", "EstimatedSalary",
            "GeographyVec", "GenderVec"
        ],
        outputCol="features"
    )
    
    scaler = StandardScaler(inputCol="features", outputCol="scaledFeatures", withStd=True, withMean=False)
    
    # Model selection
    if model_type == "lr":
        model = LogisticRegression(
            labelCol=label_col,
            featuresCol="scaledFeatures",
            maxIter=10
        )
        stages = [geo_indexer, gender_indexer, encoder, assembler, scaler, model]
    else:  # Random Forest
        model = RandomForestClassifier(
            labelCol=label_col,
            featuresCol="features",  # RF doesn't require scaling
            numTrees=20,
            maxDepth=5,
            seed=42
        )
        stages = [geo_indexer, gender_indexer, encoder, assembler, model]
    
    return Pipeline(stages=stages)

def evaluate_model(pipeline, train_data, test_data, model_name):
    """Train and evaluate a model"""
    print(f"\n{'='*80}")
    print(f"MODEL: {model_name}")
    print(f"{'='*80}")
    
    # Training
    print(f"\nTraining {model_name}...")
    start_time = time.time()
    model = pipeline.fit(train_data)
    training_time = time.time() - start_time
    print(f"Training completed in {training_time:.2f} seconds")
    
    # Prediction
    print(f"Making predictions...")
    start_time = time.time()
    predictions = model.transform(test_data)
    predictions.cache()  # Cache for multiple evaluations
    prediction_time = time.time() - start_time
    print(f"Prediction completed in {prediction_time:.2f} seconds")
    
    # Evaluation metrics
    accuracy_eval = MulticlassClassificationEvaluator(
        labelCol="Exited", predictionCol="prediction", metricName="accuracy"
    )
    precision_eval = MulticlassClassificationEvaluator(
        labelCol="Exited", predictionCol="prediction", metricName="weightedPrecision"
    )
    recall_eval = MulticlassClassificationEvaluator(
        labelCol="Exited", predictionCol="prediction", metricName="weightedRecall"
    )
    f1_eval = MulticlassClassificationEvaluator(
        labelCol="Exited", predictionCol="prediction", metricName="f1"
    )
    auc_eval = BinaryClassificationEvaluator(
        labelCol="Exited", rawPredictionCol="rawPrediction", metricName="areaUnderROC"
    )
    
    accuracy = accuracy_eval.evaluate(predictions)
    precision = precision_eval.evaluate(predictions)
    recall = recall_eval.evaluate(predictions)
    f1 = f1_eval.evaluate(predictions)
    auc = auc_eval.evaluate(predictions)
    
    print(f"\nEvaluation Results:")
    print(f"  Accuracy:        {accuracy:.4f}")
    print(f"  Precision:       {precision:.4f}")
    print(f"  Recall:          {recall:.4f}")
    print(f"  F1 Score:        {f1:.4f}")
    print(f"  AUC-ROC:         {auc:.4f}")
    print(f"  Training Time:   {training_time:.2f} seconds")
    print(f"  Prediction Time: {prediction_time:.2f} seconds")
    
    # Show sample predictions
    print(f"\nSample Predictions:")
    predictions.select("Exited", "prediction", "probability").show(5, truncate=False)
    
    # Confusion matrix
    print(f"\nConfusion Matrix:")
    predictions.groupBy("Exited", "prediction").count().orderBy("Exited", "prediction").show()
    
    predictions.unpersist()
    
    return {
        'name': model_name,
        'accuracy': accuracy,
        'precision': precision,
        'recall': recall,
        'f1': f1,
        'auc': auc,
        'training_time': training_time,
        'prediction_time': prediction_time
    }

def main():
    spark = SparkSession.builder.appName("ModelComparisonExperiment").getOrCreate()
    
    print("="*80)
    print("MODEL COMPARISON EXPERIMENT")
    print("Logistic Regression vs Random Forest Classifier")
    print("="*80)
    
    # Load data
    print("\nLoading dataset...")
    data = spark.read.csv(
        "hdfs:///user/hadoop/churn_input/Churn_Modelling.csv",
        header=True,
        inferSchema=True
    )
    
    print(f"Total records: {data.count()}")
    
    # Split data
    train_data, test_data = data.randomSplit([0.8, 0.2], seed=42)
    print(f"Training set: {train_data.count()} records")
    print(f"Test set: {test_data.count()} records")
    
    # Cache for performance
    train_data.cache()
    test_data.cache()
    
    # Model 1: Logistic Regression
    lr_pipeline = build_pipeline(model_type="lr")
    lr_results = evaluate_model(lr_pipeline, train_data, test_data, "Logistic Regression")
    
    # Model 2: Random Forest
    rf_pipeline = build_pipeline(model_type="rf")
    rf_results = evaluate_model(rf_pipeline, train_data, test_data, "Random Forest")
    
    # Comparison
    print("\n" + "="*80)
    print("COMPARISON SUMMARY")
    print("="*80)
    print(f"\n{'Metric':<20} {'Logistic Regression':<25} {'Random Forest':<25} {'Difference':<15}")
    print("-"*90)
    
    metrics = ['accuracy', 'precision', 'recall', 'f1', 'auc', 'training_time', 'prediction_time']
    metric_names = ['Accuracy', 'Precision', 'Recall', 'F1 Score', 'AUC-ROC', 'Training Time (s)', 'Prediction Time (s)']
    
    for metric, name in zip(metrics, metric_names):
        lr_val = lr_results[metric]
        rf_val = rf_results[metric]
        diff = rf_val - lr_val
        
        if metric in ['training_time', 'prediction_time']:
            print(f"{name:<20} {lr_val:<25.2f} {rf_val:<25.2f} {diff:+.2f}")
        else:
            print(f"{name:<20} {lr_val:<25.4f} {rf_val:<25.4f} {diff:+.4f}")
    
    print("\n" + "="*80)
    print("ANALYSIS:")
    print("="*80)
    
    # Determine winner
    if rf_results['accuracy'] > lr_results['accuracy']:
        winner = "Random Forest"
        acc_improvement = (rf_results['accuracy'] - lr_results['accuracy']) * 100
        print(f"✓ {winner} performs BETTER with {acc_improvement:.2f}% higher accuracy")
    elif lr_results['accuracy'] > rf_results['accuracy']:
        winner = "Logistic Regression"
        acc_improvement = (lr_results['accuracy'] - rf_results['accuracy']) * 100
        print(f"✓ {winner} performs BETTER with {acc_improvement:.2f}% higher accuracy")
    else:
        winner = "TIE"
        print(f"≈ Both models have SIMILAR accuracy")
    
    # Time comparison
    if lr_results['training_time'] < rf_results['training_time']:
        time_saved = rf_results['training_time'] - lr_results['training_time']
        print(f"✓ Logistic Regression is FASTER (saves {time_saved:.2f}s in training)")
    else:
        time_saved = lr_results['training_time'] - rf_results['training_time']
        print(f"✓ Random Forest is FASTER (saves {time_saved:.2f}s in training)")
    
    print("\nRECOMMENDATION:")
    if winner == "Random Forest":
        print("→ Use Random Forest for better predictive performance")
        print("  (accepts longer training time for improved accuracy)")
    elif winner == "Logistic Regression":
        print("→ Use Logistic Regression for better efficiency")
        print("  (faster training with competitive accuracy)")
    else:
        print("→ Both models are viable choices")
        print("  Consider Logistic Regression for interpretability and speed")
    
    print("="*80)
    
    train_data.unpersist()
    test_data.unpersist()
    spark.stop()

if __name__ == "__main__":
    main()
