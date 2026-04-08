import os
import json
import numpy as np
import tensorflow as tf
from tensorflow.keras.models import load_model
import cv2

def model_fn(model_dir):
    """Load the model from the model_dir. This is the first function that SageMaker runs when loading the model."""
    model = load_model(os.path.join(model_dir, 'model.h5'))
    return model

def input_fn(request_body, request_content_type):
    """Deserialize and prepare the prediction input."""
    if request_content_type == 'application/json':
        input_data = json.loads(request_body)
        # Convert the input data to the format expected by your model
        # Assuming input is a list of frames
        frames = np.array(input_data['frames'])
        return frames
    else:
        raise ValueError(f"Unsupported content type: {request_content_type}")

def predict_fn(input_data, model):
    """Apply model to the input data."""
    prediction = model.predict(input_data)
    return prediction

def output_fn(prediction, response_content_type):
    """Serialize and prepare the prediction output."""
    if response_content_type == 'application/json':
        return json.dumps({
            'prediction': prediction.tolist(),
            'class': 'Violence' if prediction[0][0] > 0.5 else 'NonViolence',
            'confidence': float(prediction[0][0])
        })
    else:
        raise ValueError(f"Unsupported content type: {response_content_type}") 