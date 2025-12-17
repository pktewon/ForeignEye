"""
Celery Tasks (M1) - (Live ETL & Neo4j Sync)
"""

import os
from celery.utils.log import get_task_logger
from app.extensions import celery_app, get_neo4j_driver, db
from app.models.concept import Concept
from app.models.relations import Concept_Relation, User_Collection

# ETL 로직 임포트 (실패 시 경고만 출력)
try:
    from etl.run import run_etl_pipeline
    ETL_LOGIC_FOUND = True
except ImportError:
    print("[경고] 'etl.run' 모듈을 찾을 수 없습니다.")
    ETL_LOGIC_FOUND = False

logger = get_task_logger(__name__)

def get_flask_app():
    from app import create_app
    return create_app(os.getenv('FLASK_ENV', 'development'))

# --- 1. Live ETL 작업 (검색 수집) ---
@celery_app.task(name='run_main_etl_task')
def run_main_etl_task(max_articles: int = 3, keyword: str = None):
    """
    사용자가 요청한 키워드(keyword)로 뉴스를 수집합니다.
    """
    if not ETL_LOGIC_FOUND:
        logger.error("ETL 로직이 없어 작업을 수행할 수 없습니다.")
        return {"success": False, "error": "ETL module missing"}

    app = get_flask_app()
    with app.app_context():
        logger.info(f"🚀 Celery: Live ETL 시작 (Keyword: {keyword}, Max: {max_articles})")
        try:
            # run.py의 함수 호출 (keyword 전달)
            result = run_etl_pipeline(max_articles=max_articles, target_keyword=keyword)
            logger.info(f"✅ Celery: Live ETL 성공. 결과: {result}")
            return result
        except Exception as e:
            logger.error(f"❌ Celery: Live ETL 실패. 오류: {e}", exc_info=True)
            raise e

# --- 2. Neo4j 동기화 작업 (P4 수집) ---
@celery_app.task(name='sync_neo4j_task')
def sync_neo4j_task(user_id):
    """
    사용자의 수집 목록(User_Collection)을 Neo4j에 동기화합니다.
    """
    app = get_flask_app()
    with app.app_context():
        # 1. MySQL에서 수집된 개념 ID 조회
        concept_rows = (
            db.session.query(User_Collection.concept_id)
            .filter(User_Collection.user_id == user_id)
            .all()
        )
        concept_ids = [row[0] for row in concept_rows]
        
        if not concept_ids:
            logger.info(f'User {user_id} has no collections to sync.')
            return

        # 2. 관련 개념 및 관계 데이터 조회
        concepts = Concept.query.filter(Concept.concept_id.in_(concept_ids)).all()
        relations = (
            Concept_Relation.query
            .filter(Concept_Relation.from_concept_id.in_(concept_ids))
            .filter(Concept_Relation.to_concept_id.in_(concept_ids))
            .all()
        )

        # 3. Neo4j로 전송할 데이터 구성
        payload_concepts = [{
            'id': c.concept_id,
            'name': c.name,
            'description': c.description_ko or "설명 없음",
            'examples': c.real_world_examples_ko or []
        } for c in concepts]
        
        payload_relations = [{
            'from': rel.from_concept_id,
            'to': rel.to_concept_id,
            'relation_type': rel.relation_type,
            'strength': rel.strength
        } for rel in relations]

        # 4. Neo4j 트랜잭션 실행
        driver = get_neo4j_driver()
        database = app.config.get('NEO4J_DATABASE', 'neo4j')

        with driver.session(database=database) as session:
            session.execute_write(
                _sync_user_collection,
                user_id,
                payload_concepts,
                payload_relations
            )
        logger.info(f'✅ Synced User {user_id}: {len(payload_concepts)} concepts, {len(payload_relations)} relations.')

def _sync_user_collection(tx, user_id, concepts, relations):
    # 1. 유저와 개념 노드 연결
    tx.run(
        """
        MERGE (u:User {user_id: $user_id})
        WITH u
        UNWIND $concepts AS concept
        MERGE (c:Concept {concept_id: concept.id})
        SET
            c.name = concept.name,
            c.description = concept.description,
            c.examples = concept.examples
        MERGE (u)-[:COLLECTED]->(c)
        """,
        user_id=user_id,
        concepts=concepts
    )

    # 2. 개념 간 관계 생성 (APOC 사용)
    if relations:
        tx.run(
            """
            UNWIND $relations AS rel
            MATCH (from:Concept {concept_id: rel.from})
            MATCH (to:Concept {concept_id: rel.to})
            CALL apoc.create.relationship(from, rel.relation_type, {strength: rel.strength}, to)
            YIELD rel AS createdRel
            RETURN count(createdRel)
            """,
            relations=relations
        )

# --- 3. Relation Analysis Task (P3 Relation Extraction) ---
@celery_app.task(name='run_relations_task')
def run_relations_task():
    """
    기존 개념들 간의 관계를 분석하고 저장합니다.
    """
    try:
        from etl.run_relations import run_relations_etl
    except ImportError:
        logger.error("ETL 로직(run_relations)을 찾을 수 없습니다.")
        return {"success": False, "error": "ETL module missing"}

    app = get_flask_app()
    with app.app_context():
        logger.info(f"🚀 Celery: Relation Analysis 시작")
        try:
            run_relations_etl()
            logger.info(f"✅ Celery: Relation Analysis 완료")
            return {"success": True}
        except Exception as e:
            logger.error(f"❌ Celery: Relation Analysis 실패. 오류: {e}", exc_info=True)
            raise e
