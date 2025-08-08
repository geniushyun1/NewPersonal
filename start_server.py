#!/usr/bin/env python3
"""
서버 시작 스크립트
이 스크립트는 Flask 애플리케이션을 시작하고 초기화 작업을 수행합니다.
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def check_dependencies():
    """필요한 패키지들이 설치되어 있는지 확인"""
    required_packages = [
        'flask', 'torch', 'torchvision', 'opencv-python', 
        'Pillow', 'numpy', 'APScheduler', 'psutil'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"❌ 누락된 패키지: {', '.join(missing_packages)}")
        print("다음 명령어로 설치하세요:")
        print("pip install -r requirements.txt")
        return False
    
    print("✅ 모든 필요한 패키지가 설치되어 있습니다.")
    return True

def check_files():
    """필요한 파일들이 존재하는지 확인"""
    required_files = [
        'app.py',
        'personal.py',
        'personal_color_model.pth',
        'templates/index.html'
    ]
    
    missing_files = []
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print(f"❌ 누락된 파일: {', '.join(missing_files)}")
        return False
    
    print("✅ 모든 필요한 파일이 존재합니다.")
    return True

def create_directories():
    """필요한 디렉토리들을 생성"""
    directories = ['logs', 'temp', 'processed_images']
    
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"📁 디렉토리 생성: {directory}")

def start_server():
    """서버 시작"""
    print("🚀 서버를 시작합니다...")
    print("=" * 50)
    
    # 환경 변수 설정
    os.environ['FLASK_ENV'] = 'development'
    os.environ['FLASK_DEBUG'] = '1'
    
    try:
        # app.py 실행
        subprocess.run([sys.executable, 'app.py'], check=True)
    except KeyboardInterrupt:
        print("\n⏹️  서버가 중단되었습니다.")
    except subprocess.CalledProcessError as e:
        print(f"❌ 서버 시작 중 오류 발생: {e}")
        return False
    
    return True

def main():
    """메인 함수"""
    print("🎨 퍼스널 컬러 분석 서버 시작")
    print("=" * 50)
    
    # 1. 의존성 확인
    print("1. 의존성 확인 중...")
    if not check_dependencies():
        return False
    
    # 2. 파일 확인
    print("\n2. 파일 확인 중...")
    if not check_files():
        return False
    
    # 3. 디렉토리 생성
    print("\n3. 디렉토리 생성 중...")
    create_directories()
    
    # 4. 서버 시작
    print("\n4. 서버 시작 중...")
    return start_server()

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1) 