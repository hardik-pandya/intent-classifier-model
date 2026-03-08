# Import the joblib library for loading the trained model
import joblib

class IntentModel:
    # Initialize the IntentModel class with the path to the trained model
    def __init__(self, model_path):
        # Load the trained pipeline model from the specified path
        self.pipeline = joblib.load(model_path)

    # Predict the intent of the given text
    def predict(self, text):
        # Predict the intent label for the input text
        pred = self.pipeline.predict([text])[0]
        # Get the probabilities for each intent class (not currently used in the return value)
        probs = self.pipeline.predict_proba([text])[0]
        # Return the predicted intent as a dictionary
        return {"intent":pred}