"""
ETL Phase 2: 개념 관계 분석 및 저장 스크립트 (Batch Mode + Sonnet)

기존 Concept 테이블의 개념들 간의 관계를 AI(Claude 3.5 Sonnet)로 분석하여
Concept_Relation 테이블(MySQL)과 Neo4j에 저장합니다.
"""

import os
import time
import random
from dotenv import load_dotenv
from flask import current_app

from app import create_app
from app.extensions import db
from app.models import Concept
from etl.ai_analyzer import AIAnalyzer
from etl.db_loader import DBLoader

# 1. 배치 사이즈 설정
BATCH_SIZE = 50
# 2. 모델 설정
MODEL_NAME = "anthropic/claude-3.5-sonnet" 

def run_relations_etl():
    print("=" * 70)
    print(f"ETL Phase 2: Concept Relations Pipeline (Batch Mode: {BATCH_SIZE})")
    print(f"Target Model: {MODEL_NAME}")
    print("=" * 70)
    print()
    
    # Step 1: DB에서 모든 개념 로드
    print("STEP 1: Loading concepts from database...")
    
    try:
        # SQLAlchemy 모델 사용
        concepts = Concept.query.all()
        
        if not concepts:
            print("\n✗ No concepts found in database.")
            return
        
        # [중요] 객체가 아닌 '이름(String)' 리스트로 변환해야 함
        concept_names = [c.name for c in concepts]
        total_concepts = len(concept_names)
        print(f"✓ Loaded {total_concepts} concepts from database")
        
    except Exception as e:
        print(f"\n✗ Failed to load concepts from database: {e}")
        return
    
    print()
    
    # Step 2: 초기화
    print("STEP 2: Initializing AI analyzer and DB loader...")
    
    try:
        analyzer = AIAnalyzer(model=MODEL_NAME)
        loader = DBLoader(current_app.app_context())
        print("✓ Components initialized successfully")
    except Exception as e:
        print(f"\n✗ Failed to initialize components: {e}")
        return
    
    print()
    
    # Step 3: 배치 처리 (AI 분석 및 저장)
    print(f"STEP 3: Analyzing relations in batches...")
    print("-" * 70)
    
    # 순서를 섞어서 매번 다른 조합의 관계가 나올 수 있게 함
    random.shuffle(concept_names)
    
    total_saved = 0
    total_batches = (total_concepts + BATCH_SIZE - 1) // BATCH_SIZE
    
    for i in range(0, total_concepts, BATCH_SIZE):
        current_batch = concept_names[i : i + BATCH_SIZE]
        batch_num = (i // BATCH_SIZE) + 1
        
        print(f"\n[Batch {batch_num}/{total_batches}] Processing {len(current_batch)} concepts...")
        
        try:
            # 3-1. AI 분석 (올바른 메서드 이름 사용)
            analysis = analyzer.analyze_concept_relations(current_batch)
            
            if not analysis:
                print("   -> AI returned no results. Skipping batch.")
                continue
            
            relations = analysis.get('relations', [])
            print(f"   ✓ AI Found {len(relations)} relations")
            
            if not relations:
                continue

            # 3-2. DB 저장 (올바른 메서드 이름 사용)
            saved_count = loader.load_concept_relations(relations)
            total_saved += saved_count
            
            # API 쿨다운
            print("   💤 Sleeping for 2 seconds...")
            time.sleep(2)
            
        except Exception as e:
            print(f"   ✗ Error processing batch {batch_num}: {e}")
            continue
            
    # 최종 요약
    print()
    print("=" * 70)
    print("ETL Phase 2 Complete")
    print("=" * 70)
    print(f"✓ Total concepts: {total_concepts}")
    print(f"✓ Total relations saved: {total_saved}")
    print("=" * 70)


if __name__ == "__main__":
    load_dotenv()
    
    print("[App Context] Creating Flask app context...")
    config_name = os.getenv('FLASK_ENV', 'development')
    app = create_app(config_name)
    
    with app.app_context():
        run_relations_etl()
