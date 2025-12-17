// src/types/index.ts

// 1. 관계된 개념 (P3 기사와 연결된 회색 노드용)
export interface RelativeConcept {
  concept_id: number;
  name: string;
  relation_type: string;
  strength: number;
  description_ko?: string; // ✨ [중요] P3 툴팁을 위해 설명 필드 추가
}

// 2. 개념 타입 (MySQL/Neo4j 공통 - 파란색 노드용)
export interface Concept {
  concept_id: number;
  name: string;
  description_ko?: string; // ✨ [중요] P5 사이드바를 위해 설명 필드 필수
  real_world_examples_ko?: string[];
  is_collected?: boolean;
}

// 3. 기사 타입 (P1 목록 및 P2 초록색 노드용)
export interface Article {
  article_id: number;
  title: string;
  title_ko?: string;
  content_preview?: string;
  url: string;
  original_url?: string;
  summary_ko?: string;
  created_at: string;
  
  // P3 발견용 (이 기사에 연결된 친척 개념들)
  relative_concepts: RelativeConcept[];
  
  // P1 목록용 (배지 표시용)
  concept_count?: number;
  preview_concepts?: { concept_id: number; name: string }[];
  
  // 상세 보기용
  concepts?: Concept[]; 
}

// 4. 사용자 및 로그인 타입 (P0 인증용)
export interface User {
  user_id: number;
  username: string;
  email?: string;
}

export interface LoginResponse {
  access_token: string;
  user: User;
}

// 5. [핵심] React Flow 노드 데이터 타입 (NodeData)
// 이 부분이 없으면 'MyConceptNode' 등에서 에러가 납니다.
export type NodeType = 'myConceptNode' | 'articleNode' | 'relativeNode';

export interface NodeData {
  label?: string;
  type: NodeType;
  concept?: Concept;         // 파란색 노드 데이터
  article?: Article;         // 초록색 노드 데이터
  relativeConcept?: RelativeConcept; // 회색 노드 데이터
}

// 6. P5 전체 지식 맵 응답 타입 (Neo4j 데이터)
// 백엔드가 { nodes: [...], edges: [...] } 형태로 줍니다.
// 여기서 Node는 React Flow의 Node<NodeData> 형태입니다.
export interface KnowledgeMapResponse {
  nodes: any[]; // React Flow Node 타입 (순환 참조 방지 위해 any 또는 라이브러리 타입 사용)
  edges: any[]; // React Flow Edge 타입
}