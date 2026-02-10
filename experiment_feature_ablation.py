"""
Experiment: Feature Ablation
Compare performance with and without categorical features
"""

from pyspark.sql import SparkSession
from pyspark.ml import Pipeline
from pyspark.ml.feature import VectorAssembler, StandardScaler, StringIndexer, OneHotEncoder
from pyspark.ml.classification import LogisticRegression
from pyspark.ml.evaluation import MulticlassClassificationEvaluator, BinaryClassificationEvaluator
import time

def build_pipeline_with_categorical(label_col="Exited"):
    """Pipeline with all features including categorical"""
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
    lr = LogisticRegression(labelCol=label_col, featuresCol="scaledFeatures", maxIter=10)
    
    return Pipeline(stages=[geo_indexer, gender_indexer, encoder, assembler, scaler, lr])

def build_pipeline_without_categorical(label_col="Exited"):
    """Pipeline with only numerical features"""
    assembler = VectorAssembler(
        inputCols=[
            "CreditScore", "Age", "Tenure", "Balance",
            "NumOfProducts", "EstimatedSalary"
        ],
        outputCol="features"
    )
    
    scaler = StandardScaler(inputCol="features", outputCol="scaledFeatures", withStd=True, withMean=False)
    lr = LogisticRegression(labelCol=label_col, featuresCol="scaledFeatures", maxIter=10)
    
    return Pipeline(stages=[assembler, scaler, lr])

def evaluate_pipeline(pipeline, train_data, test_data, experiment_name):
    """Train and evaluate a pipeline"""
    print(f"\n{'='*80}")
    print(f"EXPERIMENT: {experiment_name}")
    print(f"{'='*80}")
    
    # Training
    start_time = time.time()
    model = pipeline.fit(train_data)
    training_time = time.time() - start_time
    
    # Prediction
    start_time = time.time()
    predictions = model.transform(test_data)
    prediction_time = time.time() - start_time
    
    # Evaluation
    accuracy_eval = MulticlassClassificationEvaluator(
        labelCol="Exited", predictionCol="prediction", metricName="accuracy"
    )
    f1_eval = MulticlassClassificationEvaluator(
        labelCol="Exited", predictionCol="prediction", metricName="f1"
    )
    auc_eval = BinaryClassificationEvaluator(
        labelCol="Exited", rawPredictionCol="rawPrediction", metricName="areaUnderROC"
    )
    
    accuracy = accuracy_eval.evaluate(predictions)
    f1 = f1_eval.evaluate(predictions)
    auc = auc_eval.evaluate(predictions)
    
    print(f"\nResults:")
    print(f"  Accuracy:       {accuracy:.4f}")
    print(f"  F1 Score:       {f1:.4f}")
    print(f"  AUC-ROC:        {auc:.4f}")
    print(f"  Training Time:  {training_time:.2f} seconds")
    print(f"  Prediction Time: {prediction_time:.2f} seconds")
    
    return {
        'name': experiment_name,
        'accuracy': accuracy,
        'f1': f1,
        'auc': auc,
        'training_time': training_time,
        'prediction_time': prediction_time
    }

def main():
    spark = SparkSession.builder.appName("FeatureAblationExperiment").getOrCreate()
    
    print("="*80)
    print("FEATURE ABLATION EXPERIMENT")
    print("Comparing performance WITH and WITHOUT categorical features")
    print("="*80)
    
    # Load data
    data = spark.read.csv(
        "hdfs:///user/hadoop/churn_input/Churn_Modelling.csv",
        header=True,
        inferSchema=True
    )
    
    train_data, test_data = data.randomSplit([0.8, 0.2], seed=42)
    
    # Experiment 1: With categorical features
    pipeline_with_cat = build_pipeline_with_categorical()
    results_with = evaluate_pipeline(
        pipeline_with_cat, train_data, test_data, 
        "WITH Categorical Features (Geography + Gender)"
    )
    
    # Experiment 2: Without categorical features
    pipeline_without_cat = build_pipeline_without_categorical()
    results_without = evaluate_pipeline(
        pipeline_without_cat, train_data, test_data,
        "WITHOUT Categorical Features (Numerical Only)"
    )
    
    # Comparison
    print("\n" + "="*80)
    print("COMPARISON SUMMARY")
    print("="*80)
    print(f"\n{'Metric':<20} {'With Categorical':<20} {'Without Categorical':<20} {'Difference':<15}")
    print("-"*80)
    
    acc_diff = results_with['accuracy'] - results_without['accuracy']
    f1_diff = results_with['f1'] - results_without['f1']
    auc_diff = results_with['auc'] - results_without['auc']
    time_diff = results_with['training_time'] - results_without['training_time']
    
    print(f"{'Accuracy':<20} {results_with['accuracy']:<20.4f} {results_without['accuracy']:<20.4f} {acc_diff:+.4f}")
    print(f"{'F1 Score':<20} {results_with['f1']:<20.4f} {results_without['f1']:<20.4f} {f1_diff:+.4f}")
    print(f"{'AUC-ROC':<20} {results_with['auc']:<20.4f} {results_without['auc']:<20.4f} {auc_diff:+.4f}")
    print(f"{'Training Time (s)':<20} {results_with['training_time']:<20.2f} {results_without['training_time']:<20.2f} {time_diff:+.2f}")
    
    print("\n" + "="*80)
    print("CONCLUSION:")
    if acc_diff > 0.01:
        print("✓ Categorical features IMPROVE model performance")
        print(f"  Geography and Gender provide valuable predictive signals")
    elif acc_diff < -0.01:
        print("✗ Categorical features DECREASE model performance")
        print(f"  Model performs better with numerical features only")
    else:
        print("≈ Categorical features have MINIMAL impact on performance")
        print(f"  Performance is similar with or without them")
    print("="*80)
    
    spark.stop()

if __name__ == "__main__":
    main()
