# pka_predictPangan/src/api.py
from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import numpy as np
from data_processing import load_raw, preprocess_monthly
from modeling import add_features, train_and_evaluate, predict_next_month
import os
import traceback

app = Flask(__name__)
CORS(app)  # Enable CORS untuk Vue.js

# Path ke data
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DATA_PATH = os.path.join(BASE_DIR, 'data', 'raw', 'harga_balikpapan.csv')

@app.route('/api/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()
        commodity = data.get('commodity', 'Beras')
        
        print(f"Predicting for: {commodity}")  # Debug log
        
        # Load dan proses data
        df_raw = load_raw(RAW_DATA_PATH)
        print(f"Loaded {len(df_raw)} rows")  # Debug log
        
        df_monthly = preprocess_monthly(df_raw, commodity)
        print(f"Monthly data: {len(df_monthly)} months")  # Debug log
        
        # Cek apakah data cukup
        if len(df_monthly) < 3:
            # Jika data kurang, return harga terakhir
            last_price = df_monthly['price'].iloc[-1]
            return jsonify({
                'success': True,
                'predicted_price': int(last_price),
                'commodity': commodity,
                'message': 'Data terbatas, menggunakan harga terakhir',
                'method': 'last_price',
                'data_points': len(df_monthly)
            })
        
        # Training model
        df_features = add_features(df_monthly)
        
        if len(df_features) < 5:
            # Data masih kurang untuk model
            last_price = df_monthly['price'].iloc[-1]
            return jsonify({
                'success': True,
                'predicted_price': int(last_price),
                'commodity': commodity,
                'message': 'Data terbatas untuk training model',
                'method': 'last_price',
                'data_points': len(df_monthly)
            })
        
        model, mae, rmse = train_and_evaluate(df_features)
        
        # Prediksi bulan depan
        last_row = df_features.iloc[-1]
        prediction = predict_next_month(model, last_row)
        
        return jsonify({
            'success': True,
            'predicted_price': int(prediction),
            'commodity': commodity,
            'mae': float(mae),
            'rmse': float(rmse),
            'method': 'linear_regression',
            'data_points': len(df_monthly)
        })
        
    except ValueError as e:
        print(f"ValueError: {str(e)}")  # Debug log
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400
    except Exception as e:
        print(f"Exception: {str(e)}")  # Debug log
        print(traceback.format_exc())  # Print full traceback
        return jsonify({
            'success': False,
            'error': f"Server error: {str(e)}"
        }), 500

@app.route('/api/commodities', methods=['GET'])
def get_commodities():
    try:
        df_raw = load_raw(RAW_DATA_PATH)
        commodities = sorted(df_raw['Komoditas'].unique().tolist())
        return jsonify({
            'success': True,
            'commodities': commodities
        })
    except Exception as e:
        print(f"Exception: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'success': True,
        'message': 'API is running'
    })

if __name__ == '__main__':
    print(f"Loading data from: {RAW_DATA_PATH}")
    print(f"Starting Flask server on http://localhost:5000")
    app.run(debug=True, port=5000)