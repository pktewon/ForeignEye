"""
Admin Routes - Live ETL 기능
"""

from flask import Blueprint, request
from app.utils.response import success_response, error_response
# from app.celery_tasks import run_main_etl_task (Moved inside function to avoid circular import)

bp = Blueprint('admin', __name__)

@bp.route('/collect', methods=['POST'])
def trigger_live_etl():
    """
    사용자가 입력한 키워드로 뉴스를 실시간 수집(Live ETL)
    
    Request Body:
        {
            "keyword": "Generative AI"
        }
    
    Returns:
        JSON 응답 (백그라운드 작업 시작 확인)
    """
    try:
        from app.celery_tasks import run_main_etl_task  # [FIX] Circular Import 방지
        
        data = request.get_json()
        
        if not data:
            return error_response(
                code='INVALID_REQUEST',
                message='요청 본문이 비어있습니다.',
                status=400
            )
        
        keyword = data.get('keyword', '').strip()
        
        if not keyword:
            return error_response(
                code='MISSING_KEYWORD',
                message='키워드를 입력해주세요.',
                status=400
            )
        
        # Celery 백그라운드 태스크 실행 (비동기)
        task = run_main_etl_task.apply_async(
            kwargs={
                'max_articles': 5,  # 키워드당 최대 5개 기사 수집
                'keyword': keyword
            }
        )
        
        return success_response(
            message=f"'{keyword}' 키워드로 뉴스 수집을 시작했습니다.",
            data={
                'task_id': task.id,
                'keyword': keyword,
                'status': 'started'
            }
        )
        
    except Exception as e:
        return error_response(
            code='INTERNAL_ERROR',
            message='뉴스 수집 요청 처리 중 오류가 발생했습니다.',
            status=500,
            details=str(e)
        )

@bp.route('/collect/relations', methods=['POST'])
def trigger_relation_extraction():
    """
    (P3) 기존 개념들의 관계(Relation)를 분석하여 추출합니다.
    """
    try:
        from app.celery_tasks import run_relations_task
        
        task = run_relations_task.apply_async()
        
        return success_response(
            message="개념 관계 분석(Relation Extraction) 작업을 시작했습니다.",
            data={
                'task_id': task.id,
                'status': 'started'
            }
        )
    except Exception as e:
        return error_response(
            code='INTERNAL_ERROR',
            message='관계 분석 요청 처리 중 오류가 발생했습니다.',
            status=500,
            details=str(e)
        )
