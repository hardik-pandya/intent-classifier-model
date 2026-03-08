# Import necessary libraries for file operations, model saving, and machine learning
import os, joblib
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline

# Define training data (X) and their corresponding labels (y)
X = ["hi", "hello", "how to reset password?", "cancel my subscription?", "great service"]
y = ["greeting", "greeting", "question", "complaint", "praise"]

# Create a machine learning pipeline with a vectorizer and a classifier
pipeline = Pipeline([
    ('vectorizer', CountVectorizer()), 
    ('classifier', MultinomialNB())])

# Train the pipeline on the provided data
pipeline.fit(X, y)

# Ensure the directory for saving the model exists
os.makedirs("model/artifacts", exist_ok=True)

# Save the trained model to a file
joblib.dump(pipeline, "model/artifacts/intent_model.pkl")

# Print a success message
print("Model trained and saved successfully.")