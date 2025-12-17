"""
AI 인사이트 분석 라우트
"""

from flask import Blueprint
from app.services.analysis_service import AnalysisService
from app.utils.response import success_response, error_response

bp = Blueprint('analysis', __name__)


@bp.route('/insight', methods=['GET'])
def get_insight():
    """
    사용자의 수집 개념을 분석하여 AI 인사이트 리포트 반환
    
    GET /api/v1/analysis/insight
    
    Returns:
        JSON: {
            'success': True,
            'data': {
                'summary': 사용자 관심사 요약 (3줄, 한글),
                'trends': 기술 트렌드 분석 (한글),
                'recommendations': [추천 키워드 리스트]
            }
        }
        
    Example:
        >>> GET /api/v1/analysis/insight
        {
            "success": true,
            "data": {
                "summary": "당신은 클라우드 인프라와 컨테이너 기술에 관심이 있습니다...",
                "trends": "Kubernetes와 Docker는 현재 클라우드 네이티브 개발의 핵심...",
                "recommendations": ["Terraform", "Istio", "GitOps"]
            }
        }
    """
    try:
        # TODO: JWT 인증 구현 후 실제 user_id 추출
        user_id = 1  # 현재는 하드코딩
        
        # 인사이트 생성
        insight = AnalysisService.generate_insight(user_id)
        
        return success_response(
            data=insight,
            meta={'message': 'AI 인사이트 분석이 완료되었습니다.'}
        )
    
    except ValueError as e:
        # 비즈니스 로직 에러 (예: 개념이 없음)
        return error_response(
            code='INVALID_REQUEST',
            message=str(e),
            status=400
        )
    
    except Exception as e:
        # 시스템 에러
        return error_response(
            code='INSIGHT_GENERATION_FAILED',
            message='인사이트 생성 중 오류가 발생했습니다.',
            status=500,
            details=str(e)
        )
