"""
AI 인사이트 분석 서비스

사용자가 수집한 개념들을 분석하여 인사이트 리포트를 생성합니다.
"""

from typing import Dict, List
from app.extensions import db
from app.models.concept import Concept
from app.models.relations import User_Collection
from etl.ai_analyzer import AIAnalyzer


class AnalysisService:
    """AI 인사이트 분석 서비스"""
    
    @staticmethod
    def generate_insight(user_id: int) -> Dict:
        """
        사용자의 수집된 개념을 분석하여 AI 인사이트 리포트 생성
        
        Args:
            user_id (int): 사용자 ID
            
        Returns:
            dict: {
                'summary': 사용자 관심사 요약 (3줄),
                'trends': 기술 트렌드 분석,
                'recommendations': [추천 키워드 리스트]
            }
        """
        # 1단계: MySQL User_Collection에서 사용자가 수집한 모든 개념 이름 가져오기
        concept_names = AnalysisService._get_user_concept_names(user_id)
        
        if not concept_names:
            return {
                'summary': '아직 수집한 개념이 없습니다.',
                'trends': '기사를 읽고 개념을 수집하면 AI가 분석해드립니다.',
                'recommendations': []
            }
        
        # 2단계: AIAnalyzer를 활용하여 인사이트 생성
        analyzer = AIAnalyzer()
        insight = analyzer.generate_user_insight(concept_names)
        
        return insight
    
    @staticmethod
    def _get_user_concept_names(user_id: int) -> List[str]:
        """
        사용자가 수집한 모든 개념 이름을 가져옵니다.
        
        Args:
            user_id (int): 사용자 ID
            
        Returns:
            List[str]: 개념 이름 리스트
        """
        # User_Collection과 Concept을 조인하여 개념 이름 조회
        concepts = db.session.query(Concept.name).join(
            User_Collection,
            Concept.concept_id == User_Collection.concept_id
        ).filter(
            User_Collection.user_id == user_id
        ).order_by(
            User_Collection.collected_at.desc()
        ).all()
        
        # 튜플 리스트를 문자열 리스트로 변환
        return [concept[0] for concept in concepts]
