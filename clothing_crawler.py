import requests
from bs4 import BeautifulSoup
import json
import time
import random
from urllib.parse import quote, urljoin
import re

class ClothingCrawler:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
    
    def hex_to_color_name(self, hex_color):
        """헥스 색상 코드를 한국어 색상명으로 변환"""
        color_mapping = {
            '#FFB6C1': '연한분홍', '#FFD700': '골드', '#98FB98': '연한초록', '#87CEEB': '하늘색',
            '#DDA0DD': '연한보라', '#F0E68C': '연한노랑', '#E6E6FA': '라벤더', '#B0E0E6': '파우더블루',
            '#FFC0CB': '핑크', '#F0F8FF': '앨리스블루', '#E0FFFF': '연한청록', '#F5F5F5': '연한회색',
            '#D2691E': '초콜릿', '#CD853F': '퍼플', '#DEB887': '버지니아', '#D2B48C': '탄색',
            '#BC8F8F': '로즈브라운', '#8B4513': '새들브라운', '#000000': '블랙', '#FFFFFF': '화이트',
            '#FF1493': '딥핑크', '#0000CD': '미디엄블루', '#C0C0C0': '실버', '#800000': '마룬'
        }
        return color_mapping.get(hex_color.upper(), hex_color)
    
    def search_coupang(self, color_name, category='의류'):
        """쿠팡에서 색상별 의상 검색"""
        try:
            search_query = f"{color_name} {category}"
            encoded_query = quote(search_query)
            url = f"https://www.coupang.com/np/search?q={encoded_query}&channel=user"
            
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                products = []
                
                # 상품 정보 추출 (실제 쿠팡 구조에 맞게 수정 필요)
                items = soup.find_all('li', class_='search-product')
                
                for item in items[:5]:  # 상위 5개 상품만
                    try:
                        name_elem = item.find('div', class_='name')
                        price_elem = item.find('strong', class_='price-value')
                        img_elem = item.find('img', class_='search-product-wrap-img')
                        link_elem = item.find('a', class_='search-product-link')
                        
                        if name_elem and price_elem:
                            product = {
                                'name': name_elem.get_text(strip=True),
                                'price': price_elem.get_text(strip=True),
                                'image': img_elem.get('src') if img_elem else '',
                                'link': urljoin('https://www.coupang.com', link_elem.get('href')) if link_elem else '',
                                'source': '쿠팡'
                            }
                            products.append(product)
                    except Exception as e:
                        continue
                
                return products
            else:
                return []
        except Exception as e:
            print(f"쿠팡 크롤링 오류: {e}")
            return []
    
    def search_11st(self, color_name, category='의류'):
        """11번가에서 색상별 의상 검색"""
        try:
            search_query = f"{color_name} {category}"
            encoded_query = quote(search_query)
            url = f"https://search.11st.co.kr/Search.tmall?kwd={encoded_query}"
            
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                products = []
                
                # 11번가 상품 정보 추출
                items = soup.find_all('div', class_='c-card')
                
                for item in items[:5]:
                    try:
                        name_elem = item.find('div', class_='c-card__name')
                        price_elem = item.find('span', class_='c-card__price')
                        img_elem = item.find('img')
                        link_elem = item.find('a')
                        
                        if name_elem and price_elem:
                            product = {
                                'name': name_elem.get_text(strip=True),
                                'price': price_elem.get_text(strip=True),
                                'image': img_elem.get('src') if img_elem else '',
                                'link': urljoin('https://www.11st.co.kr', link_elem.get('href')) if link_elem else '',
                                'source': '11번가'
                            }
                            products.append(product)
                    except Exception as e:
                        continue
                
                return products
            else:
                return []
        except Exception as e:
            print(f"11번가 크롤링 오류: {e}")
            return []
    
    def search_gmarket(self, color_name, category='의류'):
        """G마켓에서 색상별 의상 검색"""
        try:
            search_query = f"{color_name} {category}"
            encoded_query = quote(search_query)
            url = f"https://browse.gmarket.co.kr/search?keyword={encoded_query}"
            
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                products = []
                
                # G마켓 상품 정보 추출
                items = soup.find_all('div', class_='box__item')
                
                for item in items[:5]:
                    try:
                        name_elem = item.find('span', class_='text__item')
                        price_elem = item.find('strong', class_='text__value')
                        img_elem = item.find('img')
                        link_elem = item.find('a')
                        
                        if name_elem and price_elem:
                            product = {
                                'name': name_elem.get_text(strip=True),
                                'price': price_elem.get_text(strip=True),
                                'image': img_elem.get('src') if img_elem else '',
                                'link': urljoin('https://www.gmarket.co.kr', link_elem.get('href')) if link_elem else '',
                                'source': 'G마켓'
                            }
                            products.append(product)
                    except Exception as e:
                        continue
                
                return products
            else:
                return []
        except Exception as e:
            print(f"G마켓 크롤링 오류: {e}")
            return []
    
    def get_clothing_recommendations(self, season, color_hex_list):
        """퍼스널 컬러 분석 결과에 따른 의상 추천"""
        all_products = []
        
        for color_hex in color_hex_list:
            color_name = self.hex_to_color_name(color_hex)
            
            # 여러 쇼핑몰에서 검색
            coupang_products = self.search_coupang(color_name)
            st11_products = self.search_11st(color_name)
            gmarket_products = self.search_gmarket(color_name)
            
            # 결과 합치기
            color_products = coupang_products + st11_products + gmarket_products
            
            # 색상 정보 추가
            for product in color_products:
                product['recommended_color'] = color_name
                product['color_hex'] = color_hex
            
            all_products.extend(color_products)
            
            # 요청 간격 조절
            time.sleep(random.uniform(1, 3))
        
        return all_products
    
    def get_mock_recommendations(self, season, color_hex_list):
        """실제 크롤링 대신 목업 데이터 반환 (테스트용)"""
        mock_products = []
        
        for color_hex in color_hex_list:
            color_name = self.hex_to_color_name(color_hex)
            
            # 목업 상품 데이터
            mock_items = [
                {
                    'name': f'{color_name} 컬러 상의',
                    'price': '29,900원',
                    'image': 'https://via.placeholder.com/200x200',
                    'link': 'https://example.com/product1',
                    'source': '쿠팡',
                    'recommended_color': color_name,
                    'color_hex': color_hex
                },
                {
                    'name': f'{color_name} 톤 원피스',
                    'price': '45,000원',
                    'image': 'https://via.placeholder.com/200x200',
                    'link': 'https://example.com/product2',
                    'source': '11번가',
                    'recommended_color': color_name,
                    'color_hex': color_hex
                },
                {
                    'name': f'{color_name} 니트 스웨터',
                    'price': '35,000원',
                    'image': 'https://via.placeholder.com/200x200',
                    'link': 'https://example.com/product3',
                    'source': 'G마켓',
                    'recommended_color': color_name,
                    'color_hex': color_hex
                }
            ]
            
            mock_products.extend(mock_items)
        
        return mock_products 