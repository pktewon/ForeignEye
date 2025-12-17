# VM 배포 변경사항 문서

## 📋 작업 개요
**작업일**: 2025년 11월 26일  
**작업 목적**: AI 인사이트 분석 기능 UI 추가 (백엔드 API 대기 상태)  
**영향 범위**: Frontend만 수정됨

---

## 🎯 추가된 기능

### AI 인사이트 분석 UI
사용자가 수집한 기술 개념들을 분석하여 다음 정보를 제공하는 기능의 **프론트엔드 UI**를 구현했습니다:

- **📊 기술 관심사 요약**: 사용자가 수집한 개념들을 바탕으로 관심 분야 분석
- **📈 기술 트렌드 분석**: 수집한 개념들이 현재 기술 시장에서 갖는 의미
- **💡 추천 학습 주제**: 다음에 공부할 관련 키워드 제안

---

## 📁 변경된 파일 목록

### ✅ Frontend (수정 1개)

#### 1. `ForeignEye-Frontend/src/pages/GlobalMapPage.tsx`
**변경 사항**:
- Chakra UI v3 호환성 개선
  - `IconButton` → `Button`으로 변경
  - `Modal` 컴포넌트 → `Dialog` 컴포넌트로 변경 (Chakra UI v3)
  - `Divider` → `Box` separator로 변경
  - `toaster` import 제거 (alert()로 대체)
- AI 인사이트 분석 UI 추가
  - 우측 하단 플로팅 버튼 (🧠 아이콘)
  - 인사이트 모달 창 (Summary, Trends, Recommendations 섹션)
  - API 호출 함수 `handleFetchInsight()`
- TypeScript 타입 안정성 향상
  - `Node` 타입 명시적 import
  - `MiniMap` nodeColor 함수에 타입 추가

**API 엔드포인트**: `GET http://localhost:5001/api/v1/analysis/insight`
**현재 상태**: ⚠️ 백엔드 API 미구현 (UI만 준비됨)

---

## ⚠️ 중요 사항

### 백엔드 API 미구현
현재 **프론트엔드 UI만 구현**된 상태이며, 백엔드 API는 구현되지 않았습니다.

#### 동작 흐름
1. 사용자가 GlobalMapPage에서 우측 하단 🧠 버튼 클릭
2. `GET /api/v1/analysis/insight` API 호출 시도
3. **현재 상태**: API 엔드포인트가 없어 오류 발생
4. 오류 시 alert() 메시지 표시: "인사이트 분석에 실패했습니다."

#### 백엔드 구현 필요 사항 (추후 작업)
프론트엔드가 기대하는 API 응답 형식:

```json
{
  "code": "SUCCESS",
  "message": "AI 인사이트 분석이 완료되었습니다.",
  "data": {
    "summary": "사용자의 기술 관심사 요약 (한국어, 3줄)",
    "trends": "기술 트렌드 분석 (한국어, 2-3문장)",
    "recommendations": ["키워드1", "키워드2", "키워드3"]
  }
}
```

**필요한 백엔드 작업**:
- `backend/app/routes/analysis.py` 생성 및 라우트 구현
- `backend/app/services/analysis_service.py` 생성
- `backend/etl/ai_analyzer.py`에 `generate_user_insight()` 메서드 추가
- `backend/app/__init__.py`에 analysis 블루프린트 등록

---

## 🚀 VM 배포 절차

### 1. 변경 파일 복사
```bash
# Frontend 파일
ForeignEye-Frontend/src/pages/GlobalMapPage.tsx
```

### 2. 프론트엔드 재빌드
```bash
cd ForeignEye-Frontend
npm install  # 의존성 확인
npm run build  # 프로덕션 빌드
```

### 3. 개발 서버 재시작 (개발 환경)
```bash
npm run dev
```

### 4. 동작 확인
1. GlobalMapPage 접속 (`/global-map`)
2. 우측 하단 🧠 버튼 존재 확인
3. 버튼 클릭 시 동작:
   - ⚠️ 현재는 API 오류 alert 표시됨 (정상)
   - 백엔드 API 구현 후 모달 창이 정상 표시되어야 함

---

## 📊 코드 변경 상세

### GlobalMapPage.tsx 주요 변경사항

#### 1. Import 변경
```typescript
// 변경 전
import { IconButton, Divider, toaster } from '@chakra-ui/react';

// 변경 후
import { Button, DialogRoot, DialogContent, ... } from '@chakra-ui/react';
import type { Node } from 'reactflow';
```

#### 2. State 추가
```typescript
const [insightData, setInsightData] = useState<InsightData | null>(null);
const [isLoadingInsight, setIsLoadingInsight] = useState(false);
const [isModalOpen, setIsModalOpen] = useState(false);
```

#### 3. API 호출 함수
```typescript
const handleFetchInsight = async () => {
  setIsLoadingInsight(true);
  try {
    const response = await fetch('http://localhost:5001/api/v1/analysis/insight', {
      method: 'GET',
      headers: { 'Content-Type': 'application/json' },
    });
    if (!response.ok) throw new Error('인사이트 분석에 실패했습니다.');
    const result = await response.json();
    setInsightData(result.data);
    setIsModalOpen(true);
  } catch (error) {
    console.error('AI 인사이트 분석 실패:', error);
    alert(error instanceof Error ? error.message : '알 수 없는 오류가 발생했습니다.');
  } finally {
    setIsLoadingInsight(false);
  }
};
```

#### 4. UI 컴포넌트 추가
- **플로팅 버튼**: 우측 하단 고정 위치 (position: absolute)
- **Dialog 모달**: Chakra UI v3 DialogRoot/DialogContent 사용
- **3개 섹션**: Summary (보라색), Trends (파란색), Recommendations (녹색 Badge)

---

## 🔧 기술 스택 변경사항

### Chakra UI v2 → v3 마이그레이션
| 항목 | v2 | v3 |
|------|----|----|
| Modal | Modal, ModalOverlay, ModalContent | DialogRoot, DialogContent |
| IconButton icon prop | `icon={<Icon />}` | `<IconButton>{<Icon />}</IconButton>` |
| Divider | `<Divider />` | `<Box h="1px" bg="gray.200" />` |
| Toast | `useToast()` hook | `toaster.create()` + `<Toaster />` |
| Badge colorScheme | `colorScheme="green"` | `colorPalette="green"` (v3) or `colorScheme` (호환 모드) |

---

## 📝 테스트 체크리스트

### Frontend 기능 테스트
- [ ] GlobalMapPage 정상 로딩
- [ ] 우측 하단 🧠 버튼 표시
- [ ] 버튼 클릭 시 로딩 스피너 표시
- [ ] API 오류 시 alert 메시지 표시 (현재 정상 동작)
- [ ] TypeScript 컴파일 오류 없음
- [ ] ESLint 오류 없음

### Backend 기능 테스트 (추후 구현 필요)
- [ ] `/api/v1/analysis/insight` 엔드포인트 응답
- [ ] 올바른 JSON 형식 반환
- [ ] 사용자별 데이터 조회 (user_id 기반)
- [ ] AI 분석 결과 생성 (OpenRouter API)

---

## 🐛 알려진 이슈

### 1. 백엔드 API 미구현
**현상**: 🧠 버튼 클릭 시 "인사이트 분석에 실패했습니다." alert 표시  
**원인**: 백엔드 `/api/v1/analysis/insight` 엔드포인트 없음  
**해결 방법**: 백엔드 API 구현 필요

### 2. Chakra UI v3 호환성
**현상**: 일부 Chakra UI 컴포넌트 prop 변경  
**해결**: 이미 v3 문법으로 수정 완료

---

## 📞 문의 및 이슈

변경사항 관련 문의사항이나 이슈가 있을 경우:
1. 프론트엔드 UI 문제: GlobalMapPage.tsx 확인
2. Chakra UI 관련: v3 마이그레이션 가이드 참조
3. 백엔드 API: 추후 구현 필요

---

**문서 작성일**: 2025년 11월 26일  
**문서 버전**: 1.0  
**작성자**: AI Assistant
