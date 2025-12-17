# VM 배포 빠른 체크리스트

## ✅ 변경 파일 (1개)

```
ForeignEye-Frontend/src/pages/GlobalMapPage.tsx
```

---

## 🎯 변경 목적

**AI 인사이트 분석 UI 추가** (백엔드 API는 미구현)

---

## 📦 배포 명령어

### Frontend 재빌드
```bash
cd ForeignEye-Frontend
npm install
npm run build
```

### 개발 서버 재시작
```bash
npm run dev
```

---

## ⚠️ 주의사항

### 1. 백엔드 API 미구현
- **엔드포인트**: `GET /api/v1/analysis/insight`
- **현재 상태**: API 없음 (🧠 버튼 클릭 시 오류 발생 → 정상)
- **추후 작업**: 백엔드 API 구현 필요

### 2. 예상 동작
- ✅ 우측 하단 🧠 버튼 표시됨
- ✅ 버튼 클릭 시 로딩 스피너 표시
- ⚠️ API 호출 실패 → alert("인사이트 분석에 실패했습니다.")
- 🔜 백엔드 구현 후 → 모달 창에 AI 분석 결과 표시

---

## 🔍 테스트 항목

- [ ] GlobalMapPage 접속 확인 (`/global-map`)
- [ ] 🧠 버튼 우측 하단에 표시됨
- [ ] 버튼 클릭 시 스피너 작동
- [ ] 오류 alert 표시 (현재는 정상)
- [ ] TypeScript 컴파일 성공
- [ ] 콘솔 에러 없음

---

## 📋 백엔드 구현 필요사항 (추후)

### API 응답 형식
```json
{
  "code": "SUCCESS",
  "data": {
    "summary": "사용자 관심사 요약",
    "trends": "기술 트렌드 분석",
    "recommendations": ["키워드1", "키워드2", "키워드3"]
  }
}
```

### 필요 파일 (미구현)
```
backend/app/routes/analysis.py
backend/app/services/analysis_service.py
backend/etl/ai_analyzer.py (generate_user_insight 메서드)
backend/app/__init__.py (블루프린트 등록)
```

---

## 📞 빠른 참조

| 항목 | 내용 |
|------|------|
| 변경 파일 수 | 1개 (Frontend만) |
| 백엔드 변경 | 없음 |
| 새 기능 | AI 인사이트 UI (API 대기) |
| Chakra UI | v3 호환 완료 |
| 배포 영향 | Frontend만 재빌드 |

---

**마지막 업데이트**: 2025년 11월 26일
