"""
Knowledge Map Service (Neo4j-based, optimized & with fallback)
"""

from typing import Dict
from app.extensions import db
from app.models import Concept, User_Collection
from etl.neo4j_client import neo4j_conn

class KnowledgeMapService:
    """지식 맵 서비스 (Neo4j 기반)"""

    @staticmethod
    def get_user_knowledge_map(user_id: int) -> Dict:
        # 1) MySQL에서 수집 개념 이름 로드
        collected = (
            db.session.query(Concept.name)
            .join(User_Collection, User_Collection.concept_id == Concept.concept_id)
            .filter(User_Collection.user_id == user_id)
            .all()
        )
        
        # [수정] .lower() 제거 -> 원본 이름 그대로 사용
        collected_names = [name for (name,) in collected]
        
        if not collected_names:
            return {"nodes": [], "edges": []}

        # 2) Neo4j: 관계 조회
        cypher = """
        MATCH (c1:Concept)-[r]-(c2:Concept)
        WHERE c1.name IN $names AND c2.name IN $names AND c1 <> c2
        RETURN DISTINCT
          c1.name AS src,
          coalesce(c1.description, c1.description_ko, '') AS src_desc,
          c2.name AS dst,
          coalesce(c2.description, c2.description_ko, '') AS dst_desc,
          type(r) AS rel_type,
          elementId(r) AS rid,
          r.strength AS strength
        """
        
        try:
            result = neo4j_conn.execute_query(
                cypher, 
                {"names": collected_names}
            )
        except Exception as e:
            print(f"[KnowledgeMapService] Neo4j query error: {e}")
            return {"nodes": [], "edges": []}

        nodes = {}
        edges = []
        seen_edges = set()

        # 3) 결과 처리
        if result:
            for row in result:
                src = row.get("src")
                dst = row.get("dst")
                rel_type = row.get("rel_type")
                rid = row.get("rid")
                strength = row.get("strength", 5)

                # 노드 생성
                if src and src not in nodes:
                    nodes[src] = {
                        "id": src,
                        "type": "myConceptNode",
                        "position": {"x": 0, "y": 0},
                        "data": {
                            "type": "myConceptNode",
                            "concept": {"name": src, "description_ko": row.get("src_desc", "")}
                        }
                    }
                if dst and dst not in nodes:
                    nodes[dst] = {
                        "id": dst,
                        "type": "myConceptNode",
                        "position": {"x": 0, "y": 0},
                        "data": {
                            "type": "myConceptNode",
                            "concept": {"name": dst, "description_ko": row.get("dst_desc", "")}
                        }
                    }

                # 엣지 생성
                if src and dst and rel_type:
                    key = tuple(sorted([src, dst]) + [rel_type])
                    if key in seen_edges: continue
                    seen_edges.add(key)

                    edges.append({
                        "id": f"rel-{rid}",
                        "source": src,
                        "target": dst,
                        "label": rel_type.replace("_", " ").title(),
                        "animated": True,
                        "style": {"stroke": "#4299E1", "strokeWidth": 2},
                        "data": {"relation_type": rel_type}
                    })

        # 4) Fallback: 관계 없는 노드도 추가
        for name in collected_names:
            if name not in nodes:
                nodes[name] = {
                    "id": name,
                    "type": "myConceptNode",
                    "position": {"x": 0, "y": 0},
                    "data": {
                        "type": "myConceptNode",
                        "concept": {
                            "name": name, 
                            "description_ko": "(설명 없음)"
                        }
                    }
                }

        return {"nodes": list(nodes.values()), "edges": edges}
