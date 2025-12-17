"""
웹 스크래퍼 (Trafilatura + BeautifulSoup fallback)
"""

import requests
import trafilatura
from bs4 import BeautifulSoup
from typing import Optional


class WebScraper:
    def __init__(self, timeout: int = 15):
        self.timeout = timeout
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                          'AppleWebKit/537.36 (KHTML, like Gecko) '
                          'Chrome/91.0.4472.124 Safari/537.36'
        }

    def scrape_article(self, url: str) -> Optional[str]:
        try:
            # 1️⃣ Trafilatura 시도
            downloaded = trafilatura.fetch_url(url)
            if downloaded:
                text = trafilatura.extract(downloaded)
                if text and len(text.strip()) > 100:
                    print(f"  ✓ Trafilatura scraped {len(text)} chars from {url}")
                    return text

            # 2️⃣ Fallback: BeautifulSoup
            response = requests.get(url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')

            text = self._extract_text(soup)
            if text and len(text.strip()) > 100:
                print(f"  ✓ BeautifulSoup scraped {len(text)} chars from {url}")
                return text

            print(f"  ✗ No content found in article: {url}")
            return None

        except Exception as e:
            print(f"  ✗ Scraping error for {url}: {e}")
            return None

    def _extract_text(self, soup: BeautifulSoup) -> str:
        for script in soup(['script', 'style', 'nav', 'header', 'footer', 'aside']):
            script.decompose()

        article_tag = soup.find('article')
        if article_tag:
            paragraphs = article_tag.find_all('p')
            text = ' '.join(p.get_text().strip() for p in paragraphs if p.get_text().strip())
            if text:
                return text

        paragraphs = soup.find_all('p')
        return ' '.join(p.get_text().strip() for p in paragraphs if p.get_text().strip())
