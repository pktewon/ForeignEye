"""
데이터베이스 적재기 (Flush Only - Commit은 run.py에서)
"""
from typing import Dict, Optional, List
from urllib.parse import urlparse, urlunparse
import traceback
from app.extensions import db
from app.models import Article, Concept, Article_Concept, Concept_Relation
from etl.neo4j_client import neo4j_conn

PLACEHOLDER_DESCRIPTION = "(Placeholder) 기사에서 이 개념이 어떻게 사용되는지 확인하세요."

class DBLoader:
    def __init__(self, app_context):
        self.app_context = app_context

    def _normalize_url(self, url: str) -> str:
        parsed = urlparse(url)
        return urlunparse((parsed.scheme, parsed.netloc, parsed.path, '', '', ''))

    def load_article_data(self, article_data: Dict, analysis: Dict) -> Optional[int]:
        # [중요] 여기서는 commit을 하지 않습니다! flush만 합니다.
        try:
            # 1. URL 정규화 및 중복 체크
            url = self._normalize_url(article_data.get('url', ''))
            if not url: return None

            # Stale State 방지 (캐시 날림)
            db.session.expire_all()
            
            existing = Article.query.filter_by(original_url=url).first()
            if existing:
                print(f"  ⊘ Article already exists (ID: {existing.article_id})")
                return None

            # 2. 기사 생성
            new_article = Article(
                title=article_data.get('title', 'Untitled'),
                title_ko=analysis.get('title_ko', '분석 실패'),
                original_url=url,
                summary_ko=analysis.get('summary_ko', '')
            )
            db.session.add(new_article)
            db.session.flush() # ID 생성 (메모리 상)

            # 3. 개념 연결
            concept_names = analysis.get('concept_names', [])
            linked_count = 0
            if concept_names:
                for c_name in concept_names:
                    concept = self._get_or_create_concept(c_name)
                    if concept and self._link_concept_to_article(new_article, concept):
                        linked_count += 1
            
            print(f"  ✓ Prepared Article (ID: {new_article.article_id}) with {linked_count} concepts")
            return new_article.article_id

        except Exception as e:
            print(f"  ✗ Loader Error: {e}")
            return None

    def _get_or_create_concept(self, concept_name: str) -> Optional[Concept]:
        name = (concept_name or '').strip().lower()
        if not name: return None

        db.session.expire_all()
        concept = Concept.query.filter_by(name=name).first()
        
        if not concept:
            concept = Concept(name=name, description_ko=PLACEHOLDER_DESCRIPTION)
            db.session.add(concept)
            db.session.flush()
            
            # Neo4j Dual Write
            try:
                safe_desc = PLACEHOLDER_DESCRIPTION.replace("'", "\\'")
                neo4j_conn.execute_query(
                    f"""
		    MERGE (c:Concept {{name: '{name}'}})
		    SET c.description = '{safe_desc}',
		    c.description_ko = '{safe_desc_ko}'
		    """
                )
            except: pass
            
        return concept

    def _link_concept_to_article(self, article, concept) -> bool:
        db.session.expire_all()
        exists = Article_Concept.query.filter_by(article_id=article.article_id, concept_id=concept.concept_id).first()
        if not exists:
            db.session.add(Article_Concept(article_id=article.article_id, concept_id=concept.concept_id))
            return True
        return False

    def load_concept_relations(self, relations: List[Dict]) -> int:
        # 관계 저장은 독립적이므로 여기서 커밋까지 수행
        try:
            db.session.expire_all()
            saved = 0
            for rel in relations:
                src_name = rel.get('from', '').strip().lower()
                dst_name = rel.get('to', '').strip().lower()
                rel_type = rel.get('relation_type', '').strip()
                
                if not all([src_name, dst_name, rel_type]): continue
                
                src = Concept.query.filter_by(name=src_name).first()
                dst = Concept.query.filter_by(name=dst_name).first()
                if not src or not dst: continue
                
                existing = Concept_Relation.query.filter_by(
                    from_concept_id=src.concept_id, 
                    to_concept_id=dst.concept_id, 
                    relation_type=rel_type
                ).first()
                
                if not existing:
                    db.session.add(Concept_Relation(
                        from_concept_id=src.concept_id,
                        to_concept_id=dst.concept_id,
                        relation_type=rel_type,
                        strength=5
                    ))
                    # Neo4j
                    try:
                        neo4j_conn.execute_query(
                            f"MATCH (a:Concept {{name: '{src_name}'}}) "
                            f"MATCH (b:Concept {{name: '{dst_name}'}}) "
                            f"MERGE (a)-[:{rel_type} {{strength: 5}}]->(b)"
                        )
                    except: pass
                    saved += 1
            
            db.session.commit() # 여기는 커밋 함
            print(f"  ✓ Saved {saved} relations")
            return saved
        except Exception as e:
            db.session.rollback()
            print(f"Relation Error: {e}")
            return 0
