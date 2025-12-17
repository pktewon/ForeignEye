"""
OpenRouter(Claude) API를 사용하여 기사 및 개념 관계를 분석하는 모듈 (M3 고도화)
"""
import os
import json
import re
import requests
from typing import Dict, List, Optional

class AIAnalyzer:
    def __init__(self, model: str = "anthropic/claude-3-haiku"):
        self.api_key = os.getenv('OPENROUTER_API_KEY')
        self.model = model
        self.site_url = "https://foreigneye.com"
        self.site_name = "ForeignEye"

        if not self.api_key:
            raise ValueError("OPENROUTER_API_KEY is not set")

    def _call_llm(self, system_prompt: str, user_prompt: str) -> Optional[str]:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": self.site_url,
            "X-Title": self.site_name,
        }
        data = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": 0.1,
            "response_format": {"type": "json_object"}
        }

        try:
            response = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=headers,
                json=data,
                timeout=60
            )
            response.raise_for_status()
            result = response.json()
            if "choices" not in result:
                print("   ✗ Unexpected API response:", json.dumps(result, indent=2))
                return None
            return result['choices'][0]['message']['content']
        except Exception as e:
            print(f"   ✗ AI API Error: {e}")
            return None

    def analyze_article(self, content: str) -> Dict:
        system_prompt = """
        You are a tech news analyst.
        Analyze the article and extract:
        1. title_ko: Korean translation.
        2. summary_ko: A concise 3-sentence summary in Korean.
        3. concept_names: List of 5 key technical concepts (English only).
        
        IMPORTANT: Use Canonical Names (e.g., 'AI' instead of 'Artificial Intelligence').
        Return JSON format.
        """
        response_text = self._call_llm(system_prompt, f"Article:\n{content[:12000]}")
        parsed = self._parse_json(response_text)
        if not parsed:
            return {
                "title_ko": "분석 실패",
                "summary_ko": "AI 분석에 실패했습니다.",
                "concept_names": []
            }
        return parsed

    def analyze_concept_relations(self, concepts: List[str]) -> Dict:
        system_prompt = """
        You are a Knowledge Graph Architect.
        Analyze the list of concepts and identify relationships.
        Allowed Relations: USED_IN, IS_A_TYPE_OF, PART_OF, RELATED_TO, ENABLE
        Return JSON: { "relations": [{"from":.., "to":.., "relation_type":..}] }
        """
        user_prompt = f"Concepts List: {json.dumps(concepts)}"
        response_text = self._call_llm(system_prompt, user_prompt)
        parsed = self._parse_json(response_text)
        if not parsed:
            return {"relations": []}
        return parsed

    def generate_user_insight(self, concept_names: List[str]) -> Dict:
        """(Phase 3) 사용자 수집 개념 기반 인사이트 도출"""
        system_prompt = """
        You are a Technical Career Mentor.
        Based on the user's collected technical concepts, provide an insight report in Korean.
        
        Return JSON format:
        {
            "summary": "사용자의 기술 관심사 3줄 요약 (친절한 어조)",
            "trends": "이 개념들이 현재 기술 시장에서 갖는 의미와 트렌드 분석",
            "recommendations": ["추천키워드1", "추천키워드2", "추천키워드3"]
        }
        """
        # GraphRAG 흉내내기: 단순 목록뿐만 아니라 "Graph Context"라는 힌트를 줌
        user_prompt = f"""
        User's Collected Concepts: {', '.join(concept_names[:50])}
        
        Please analyze the hidden connections between these concepts and suggest a learning path.
        """
        
        response_text = self._call_llm(system_prompt, user_prompt)
        parsed = self._parse_json(response_text)
        
        if not parsed:
            return {
                "summary": "분석을 완료하지 못했습니다.",
                "trends": "데이터가 부족하거나 AI 응답이 지연되었습니다.",
                "recommendations": []
            }
        return parsed

    def _parse_json(self, text: Optional[str]) -> Optional[Dict]:
        if not text: return None
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            try:
                match = re.search(r'\{.*\}', text, re.DOTALL)
                if match: return json.loads(match.group())
            except: pass
            return None