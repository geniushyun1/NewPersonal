from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import os
from personal import load_model, predict_personal_color, get_color_recommendations, get_clothing_recommendations
import cv2
import numpy as np
import base64

app = Flask(__name__)
CORS(app)

# 모델 로드
model = load_model()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/analyze', methods=['POST'])
def analyze():
    try:
        # JSON 데이터에서 이미지 받기
        data = request.get_json()
        if not data or 'image' not in data:
            return jsonify({'error': 'No image data provided'}), 400

        # Base64 이미지 데이터 디코딩
        image_data = data['image'].split(',')[1] if ',' in data['image'] else data['image']
        image_bytes = base64.b64decode(image_data)
        
        # 이미지를 numpy 배열로 변환
        nparr = np.frombuffer(image_bytes, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if image is None:
            return jsonify({'error': 'Invalid image data'}), 400
            
        # 예측 수행
        prediction, confidence = predict_personal_color(model, image)
        
        # 색상 추천 가져오기
        recommendations = get_color_recommendations(prediction)
        
        return jsonify({
            'prediction': prediction,
            'confidence': float(confidence),
            'recommendations': recommendations
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/clothing', methods=['POST'])
def get_clothing():
    """퍼스널 컬러 분석 결과에 따른 의상 추천 API"""
    try:
        data = request.get_json()
        if not data or 'season' not in data or 'colors' not in data:
            return jsonify({'error': 'Season and colors data required'}), 400
        
        season = data['season']
        colors = data['colors']
        use_mock = data.get('use_mock', True)  # 기본값은 목업 데이터 사용
        
        # 의상 추천 가져오기
        clothing_recommendations = get_clothing_recommendations(season, colors, use_mock)
        
        return jsonify({
            'season': season,
            'recommended_colors': colors,
            'clothing_items': clothing_recommendations,
            'total_items': len(clothing_recommendations)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True) 