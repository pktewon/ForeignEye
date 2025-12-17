"""
GNews API 크롤러 (Manual URL Construction)
"""
import os
import requests
import urllib.parse
from typing import List, Dict, Optional

class GNewsFetcher:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv('GNEWS_API_KEY')
        if not self.api_key:
            raise ValueError("GNEWS_API_KEY missing")

    def fetch_articles(
        self,
        query: Optional[str] = None,
        category: str = 'technology',
        lang: str = 'en',
        country: str = 'us',
        max_results: int = 3,
        sortby: str = 'publishedAt'
    ) -> List[Dict[str, str]]:
        
        # [핵심] requests params를 쓰지 않고 URL을 직접 만듭니다.
        # 이렇게 하면 인코딩 문제를 우리가 100% 통제할 수 있습니다.
        
        base_url = "https://gnews.io/api/v4"
        
        if query:
            # 검색 모드
            endpoint = "/search"
            # 검색어 인코딩 (공백 -> %20 등)
            encoded_query = urllib.parse.quote(query)
            query_string = f"q={encoded_query}&lang={lang}&country={country}&max={max_results}&apikey={self.api_key}&in=title,description&sortby={sortby}"
        else:
            # 카테고리 모드
            endpoint = "/top-headlines"
            query_string = f"category={category}&lang={lang}&country={country}&max={max_results}&apikey={self.api_key}"

        full_url = f"{base_url}{endpoint}?{query_string}"
        print(f"🔍 Requesting: {full_url}")

        try:
            # params=None으로 설정하여 requests의 개입 차단
            response = requests.get(full_url, timeout=15)
            
            if response.status_code != 200:
                print(f"✗ API Error {response.status_code}: {response.text}")
            
            response.raise_for_status()
            data = response.json()

            articles = []
            for article in data.get('articles', []):
                articles.append({
                    'title': article.get('title', 'No title'),
                    'url': article.get('url', ''),
                    'description': article.get('description', ''),
                    'published_at': article.get('publishedAt', ''),
                    'source': article.get('source', {}).get('name', 'Unknown')
                })

            print(f"✓ Fetched {len(articles)} articles")
            return articles

        except Exception as e:
            print(f"✗ Error: {e}")
            raise

    def validate_api_key(self) -> bool:
        try:
            url = f"https://gnews.io/api/v4/top-headlines?category=technology&max=1&apikey={self.api_key}"
            return requests.get(url, timeout=5).status_code == 200
        except:
            return False
