#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
의상 크롤링 기능 테스트 스크립트
"""

from clothing_crawler import ClothingCrawler

def test_clothing_crawler():
    """의상 크롤링 기능 테스트"""
    print("의상 크롤링 기능 테스트를 시작합니다...")
    
    # 크롤러 인스턴스 생성
    crawler = ClothingCrawler()
    
    # 테스트 색상들
    test_colors = ['#FFB6C1', '#FFD700', '#87CEEB']  # 봄 톤 색상들
    test_season = '봄'
    
    print(f"\n테스트 시즌: {test_season}")
    print(f"테스트 색상: {test_colors}")
    
    # 목업 데이터 테스트
    print("\n=== 목업 데이터 테스트 ===")
    mock_results = crawler.get_mock_recommendations(test_season, test_colors)
    
    print(f"총 {len(mock_results)}개의 의상 추천 결과:")
    for i, item in enumerate(mock_results, 1):
        print(f"{i}. {item['name']} - {item['price']} ({item['source']})")
        print(f"   추천 색상: {item['recommended_color']} ({item['color_hex']})")
        print()
    
    # 실제 크롤링 테스트 (선택적)
    test_real_crawling = input("\n실제 웹 크롤링을 테스트하시겠습니까? (y/n): ").lower().strip()
    
    if test_real_crawling == 'y':
        print("\n=== 실제 웹 크롤링 테스트 ===")
        print("주의: 실제 웹사이트 크롤링은 시간이 오래 걸릴 수 있습니다.")
        
        try:
            real_results = crawler.get_clothing_recommendations(test_season, test_colors[:1])  # 첫 번째 색상만 테스트
            print(f"실제 크롤링 결과: {len(real_results)}개의 의상")
            
            for i, item in enumerate(real_results, 1):
                print(f"{i}. {item['name']} - {item['price']} ({item['source']})")
                print(f"   추천 색상: {item['recommended_color']} ({item['color_hex']})")
                print()
                
        except Exception as e:
            print(f"실제 크롤링 중 오류 발생: {e}")
            print("목업 데이터를 사용하는 것을 권장합니다.")
    
    print("\n테스트 완료!")

if __name__ == "__main__":
    test_clothing_crawler()
