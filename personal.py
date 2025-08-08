import os
import torch
import torch.nn as nn
from torchvision import transforms, models
import cv2
from PIL import Image

def load_model():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = models.resnet18(pretrained=True)
    model.fc = nn.Linear(model.fc.in_features, 4)
    
    # 저장된 모델 불러오기
    try:
        model.load_state_dict(torch.load('personal_color_model.pth'))
        print("저장된 모델을 불러왔습니다.")
    except:
        print("저장된 모델이 없습니다. 새로운 모델을 사용합니다.")
    
    model = model.to(device)
    model.eval()  # 평가 모드로 설정
    return model

def predict_personal_color(model, image):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    
    # 이미지 전처리
    transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])
    
    # OpenCV 이미지를 PIL 이미지로 변환
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    pil_image = Image.fromarray(image_rgb)
    
    # 이미지 변환
    image_tensor = transform(pil_image).unsqueeze(0).to(device)
    
    with torch.no_grad():
        outputs = model(image_tensor)
        probabilities = torch.nn.functional.softmax(outputs, dim=1)
        confidence, predicted = torch.max(probabilities, 1)
    
    classes = ['가을', '봄', '여름', '겨울']
    predicted_season = classes[predicted.item()]
    
    return predicted_season, confidence.item()

def get_color_recommendations(season):
    recommendations = {
        '봄': ['#FFB6C1', '#FFD700', '#98FB98', '#87CEEB', '#DDA0DD', '#F0E68C'],
        '여름': ['#E6E6FA', '#B0E0E6', '#FFC0CB', '#F0F8FF', '#E0FFFF', '#F5F5F5'],
        '가을': ['#D2691E', '#CD853F', '#DEB887', '#D2B48C', '#BC8F8F', '#8B4513'],
        '겨울': ['#000000', '#FFFFFF', '#FF1493', '#0000CD', '#C0C0C0', '#800000']
    }
    return recommendations.get(season, [])

def get_clothing_recommendations(season, color_hex_list, use_mock=True):
    """퍼스널 컬러 분석 결과에 따른 의상 추천"""
    try:
        import sys
        import os
        # 현재 디렉토리를 Python 경로에 추가
        current_dir = os.path.dirname(os.path.abspath(__file__))
        if current_dir not in sys.path:
            sys.path.append(current_dir)
        
        from clothing_crawler import ClothingCrawler
        crawler = ClothingCrawler()
        
        if use_mock:
            # 테스트용 목업 데이터 사용
            return crawler.get_mock_recommendations(season, color_hex_list)
        else:
            # 실제 웹 크롤링 사용
            return crawler.get_clothing_recommendations(season, color_hex_list)
    except ImportError as e:
        print(f"clothing_crawler 모듈을 찾을 수 없습니다: {e}")
        return []
    except Exception as e:
        print(f"의상 추천 오류: {e}")
        return [] 