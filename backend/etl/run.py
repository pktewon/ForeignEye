"""
ETL 파이프라인 실행 스크립트 (Live & Batch Collection)
"""
import os
import time
import random
import re
from dotenv import load_dotenv
from flask import current_app
from app import create_app
from app.extensions import db
from etl.gnews_fetcher import GNewsFetcher
from etl.web_scraper import WebScraper
from etl.ai_analyzer import AIAnalyzer
from etl.db_loader import DBLoader

# 🎯 개발자를 위한 고품질 기술 키워드 (최신 트렌드 반영)
TARGET_KEYWORDS = [
    # --- AI & LLM Engineering ---
    "Retrieval Augmented Generation",   # RAG (하이픈 제거)
    "LLM Fine tuning",                  # 파인튜닝 (하이픈 제거)
    "LangChain Framework",
    "AI Agents",
    "Vector Database",
    "Hugging Face",
    "Generative AI Architecture",
    "OpenAI GPT4",

    # --- Backend & Cloud Native ---
    "Kubernetes Architecture",
    "Microservices Patterns",
    "Serverless Computing",
    "Terraform IaC",
    "Docker Containers",
    "DevSecOps",
    "System Design Scalability",

    # --- Data Engineering ---
    "Apache Kafka",
    "Data Mesh",
    "PostgreSQL Performance",
    "Graph Database",

    # --- Modern Languages ---
    "Rust Programming",
    "Go Language Concurrency",
    "Python 3.12 Features",
    "TypeScript Best Practices",
    "WebAssembly Wasm",

    # --- Frontend & Mobile ---
    "React Server Components",
    "Next.js 14",
    "Flutter Cross platform",           # 하이픈 제거
    "React Native Architecture",

    # --- Future Tech & Hardware ---
    "Nvidia H100 GPU",
    "Semiconductor Technology",
    "Quantum Computing",
    "Apple Silicon",
    "Cybersecurity Zero Trust"
]

# 특수문자 제거 → GNews API 에러 방지
def sanitize_keyword(keyword: str) -> str:
    return re.sub(r'[^a-zA-Z0-9 ]', ' ', keyword)

def check_environment():
    if not os.getenv('GNEWS_API_KEY') or not os.getenv('OPENROUTER_API_KEY'):
        print("⚠️  API Key missing via .env")
        return False
    return True

def run_etl_pipeline(max_articles: int = 6, target_keyword: str = None):
    """
    ETL 실행 함수
    - target_keyword 있으면: Live ETL (단일 키워드 수집)
    - 없으면: Batch ETL (고정 + 랜덤 키워드 혼합)
    """
    print("=" * 70)
    if target_keyword:
        print(f"🎯 Live ETL: Collecting articles for '{target_keyword}'")
        keywords_to_process = [sanitize_keyword(target_keyword)]
    else:
        FIXED_KEYWORDS = ["Artificial Intelligence", "Quantum Computing", "Cybersecurity"]
        keywords_to_process = FIXED_KEYWORDS + random.sample(TARGET_KEYWORDS, 2)
        keywords_to_process = [sanitize_keyword(k) for k in keywords_to_process]
        print(f"🚀 Batch ETL: Collecting {len(keywords_to_process)} keywords")
    print("=" * 70)

    if not check_environment():
        return {"success": False, "error": "Environment check failed"}

    try:
        fetcher = GNewsFetcher()
        scraper = WebScraper()
        analyzer = AIAnalyzer()
        loader = DBLoader(current_app.app_context())
    except Exception as e:
        print(f"✗ Error initializing components: {e}")
        return {"success": False, "error": str(e)}

    total_saved = 0

    for keyword in keywords_to_process:
        print(f"\n🔎 Searching for: '{keyword}' ...")

        try:
            # GNews API 호출 (최신 기사 우선)
            articles = fetcher.fetch_articles(query=keyword, max_results=max_articles, sortby="publishedAt")

            if not articles:
                print("   -> No articles found.")
                time.sleep(1)
                continue

            keyword_saved_count = 0

            for article_data in articles:
                print(f"   - Processing: {article_data['title'][:50]}...")

                # 1. 스크래핑
                content = scraper.scrape_article(article_data['url'])
                if not content:
                    print("     x Scraping failed.")
                    continue

                # 2. AI 분석
                analysis = analyzer.analyze_article(content)
                if not analysis:
                    print("     x AI analysis failed.")
                    continue

                # 3. DB 적재 (기사 및 개념)
                article_id = loader.load_article_data(article_data, analysis)

                if article_id:
                    print(f"     ✓ Prepared for Commit (ID: {article_id})")
                    keyword_saved_count += 1
                    total_saved += 1
                    
                    # [NEW] 4. 관계 추출 및 적재 (P3 Enable)
                    concept_names = analysis.get('concept_names', [])
                    if len(concept_names) >= 2:
                        print(f"     Generating relations for {len(concept_names)} concepts...")
                        try:
                            relation_data = analyzer.analyze_concept_relations(concept_names)
                            if relation_data and 'relations' in relation_data:
                                rel_count = loader.load_concept_relations(relation_data['relations'])
                                print(f"     ✓ Saved {rel_count} relations")
                        except Exception as e:
                            print(f"     ⚠️ Relation extraction failed: {e}")

                else:
                    print("     - Skipped (Duplicate/Error)")

            # 키워드 단위 커밋
            if keyword_saved_count > 0:
                db.session.commit()
                print(f"   ✅ Committed {keyword_saved_count} articles for '{keyword}'")
            else:
                db.session.rollback()

            # API 쿨다운
            print("   💤 Sleeping for 3 seconds...")
            time.sleep(3)

        except Exception as e:
            print(f"   x Error processing keyword '{keyword}': {e}")
            db.session.rollback()
            time.sleep(3)

    print(f"\n✅ ETL Process Complete! Total new articles saved: {total_saved}")

    return {
        "success": True,
        "total_saved": total_saved,
        "keywords_processed": keywords_to_process
    }

# 하위 호환성 유지
def run_batch_etl(articles_per_keyword: int = 6, num_keywords_to_run: int = 5):
    return run_etl_pipeline(max_articles=articles_per_keyword)

if __name__ == "__main__":
    load_dotenv()
    app = create_app(os.getenv('FLASK_ENV', 'development'))

    with app.app_context():
        run_etl_pipeline(max_articles=6)
