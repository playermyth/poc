from flask import Flask, request, jsonify, render_template
import joblib
import pandas as pd

app = Flask(__name__)

# Load the model
try:
    model_data = joblib.load('model.pkl')
    model = model_data['model']
    model_features = model_data['features']
except Exception as e:
    print(f"Error loading model: {e}")
    model = None
    model_features = []

@app.route('/')
def home():
    return render_template('cafeteria.html')

@app.route('/predict', methods=['POST'])
def predict():
    if not model:
        return jsonify({'error': 'Model not loaded'}), 500

    try:
        data = request.json

        # Prepare input data matching the training features
        input_data = {
            'IsShutdown': int(data.get('IsShutdown', False)),
            'IsHolidayOfficeWorker': int(data.get('IsHolidayOfficeWorker', False)),
            'IsHolidayWork': int(data.get('IsHolidayWork', False)),
            'NoWorkHour': int(data.get('NoWorkHour', 0)),
            'OrderCount': int(data.get('OrderCount', 0))
        }

        # Handle weekday dummy variables
        weekday = data.get('Weekday', '')
        weekdays = ['MON', 'SAT', 'SUN', 'THU', 'TUE', 'WED'] # Assuming these might be present
        for d in weekdays:
            col_name = f'Weekday_{d}'
            if col_name in model_features:
                input_data[col_name] = 1 if weekday == d else 0

        # Create DataFrame and ensure columns match training data
        df = pd.DataFrame([input_data])

        # Add any missing columns with 0
        for col in model_features:
            if col not in df.columns:
                df[col] = 0

        # Reorder columns to match model
        X = df[model_features]

        # Predict
        prediction = model.predict(X)[0]

        return jsonify({'prediction': int(prediction)})

    except Exception as e:
        return jsonify({'error': str(e)}), 400

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
