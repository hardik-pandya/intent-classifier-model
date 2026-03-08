# Import necessary libraries and modules
from flask import Flask, request, jsonify
from model.intent_model import IntentModel
import os 

# Initialize the Flask application
app = Flask(__name__)

# Load the trained intent classification model
model = IntentModel("model/artifacts/intent_model.pkl")

# Define a health check endpoint
@app.route('/health', methods=['GET'])
def health():
    # Return a JSON response indicating the service is healthy
    return jsonify({"status": "ok"})

# Define an endpoint for predicting the intent of a given text
@app.route('/predict', methods=['POST'])
def predict():
    # Parse the JSON request data
    data = request.get_json()
    # Extract the "text" field from the request data
    text = data.get("text", "")
    # If no text is provided, return an error response
    if not text:
        return jsonify({"error": "No text provided"}), 400
    # Use the model to predict the intent of the provided text
    result = model.predict(text)
    # Return the prediction result as a JSON response
    return jsonify(result)

# Run the Flask application if this script is executed directly
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=6000)