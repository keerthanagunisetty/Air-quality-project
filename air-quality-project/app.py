from flask import Flask, render_template, request, jsonify
import pickle
import numpy as np

app = Flask(__name__)

# Load the trained model
with open('air_quality_model.pkl', 'rb') as f:
    model = pickle.load(f)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    try:
        # Get data from request
        data = request.json
        
        # Extract features
        features = np.array([[
            float(data['pm25']),
            float(data['pm10']),
            float(data['co2']),
            float(data['temperature']),
            float(data['humidity'])
        ]])
        
        # Make prediction
        prediction = model.predict(features)[0]
        probability = model.predict_proba(features)[0]
        
        # Get probability for predicted class
        class_index = list(model.classes_).index(prediction)
        confidence = float(probability[class_index]) * 100
        
        # Determine color and message based on prediction
        if prediction == 'Good':
            color = '#28a745'
            message = 'Air quality is satisfactory and poses little to no health risk.'
        elif prediction == 'Moderate':
            color = '#ffc107'
            message = 'Air quality is acceptable. Sensitive individuals should consider limiting prolonged outdoor exertion.'
        elif prediction == 'Unhealthy':
            color = '#fd7e14'
            message = 'Everyone may begin to experience health effects. Sensitive groups should avoid outdoor activities.'
        else:  # Hazardous
            color = '#dc3545'
            message = 'Health alert! Everyone should avoid outdoor activities.'
        
        return jsonify({
            'prediction': prediction,
            'confidence': round(confidence, 2),
            'color': color,
            'message': message
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 400

import requests

API_GATEWAY_URL = 'https://ipph91ftda.execute-api.us-east-1.amazonaws.com/prod'  # Replace with your URL

# Add this inside the /predict route after getting prediction:
try:
    log_data = {
        'pm25': data['pm25'],
        'pm10': data['pm10'],
        'co2': data['co2'],
        'temperature': data['temperature'],
        'humidity': data['humidity'],
        'prediction': prediction,
        'confidence': round(confidence, 2)
    }
    requests.post(API_GATEWAY_URL, json=log_data, timeout=3)
except:
    pass  # Continue even if logging fails

if __name__ == '__main__':
    app.run(debug=True, port=5000)