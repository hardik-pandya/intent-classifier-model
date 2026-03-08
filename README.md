# Intent Classifier Model

This repository contains a simple intent classification model built using Python, Flask, and scikit-learn. The model is trained to classify user inputs into predefined intents such as greetings, questions, complaints, and praises.

## Setup Instructions

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Installation
1. Clone this repository or download the source code.
2. Navigate to the project directory:
   ```bash
   cd /path/to/intent-classifier-model
   ```
3. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Training the Model
To train the intent classification model, run the `train.py` script:
```bash
python model/train.py
```
This will train the model and save it to `model/artifacts/intent_model.pkl`.

## Running the Application
To start the Flask application, run the `app.py` script:
```bash
python app.py
```
The application will start and listen on `http://0.0.0.0:6000`.

## Sample cURL Request
You can use the `/predict` endpoint to classify the intent of a given text. Below is an example cURL request and response:

### Request
```bash
curl -X POST \
  http://0.0.0.0:6000/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "how to reset password?"}'
```

### Response
```json
{
  "intent": "question"
}
```

## Health Check
To check if the service is running, you can use the `/health` endpoint:
```bash
curl -X GET http://0.0.0.0:6000/health
```
Response:
```json
{
  "status": "ok"
}
```

## Project Structure
```
app.py                # Flask application entry point
requirements.txt      # Python dependencies
wsgi.py               # WSGI server entry point
model/
    intent_model.py   # Intent classification model class
    train.py          # Script to train the model
    artifacts/        # Directory to store trained model artifacts
```

## License
This project is licensed under the MIT License.