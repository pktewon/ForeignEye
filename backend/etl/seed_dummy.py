"""
[M1 Capstone Demo] 고품질 더미 데이터 생성기 (MySQL + Neo4j)
사용법: docker-compose exec backend python -m etl.seed_dummy
"""
import os
from app import create_app
from app.extensions import db
from app.models import Article, Concept, Article_Concept, Concept_Relation, User_Collection
from etl.neo4j_client import neo4j_conn
import random

# ---------------------------------------------------------------------------
# 1. 고품질 데이터셋 정의 (AI, Frontend, DevOps)
# ---------------------------------------------------------------------------
DUMMY_DATA = [
    # --- AI / LLM ---
    {
        "title": "Retrieval-Augmented Generation (RAG): The Future of AI Knowledge",
        "title_ko": "RAG(검색 증강 생성): AI 지식의 미래와 할루시네이션 해결",
        "url": "https://techcrush.com/rag-future",
        "summary_ko": "LLM의 환각 현상을 줄이기 위해 외부 지식 베이스를 참조하는 RAG 기술이 주목받고 있습니다. 벡터 데이터베이스와 랭체인을 활용하여 실시간 데이터 연동이 가능해집니다. 기업용 AI 도입의 핵심 아키텍처로 자리 잡고 있습니다.",
        "concepts": [
            {"name": "RAG", "desc": "외부 데이터를 검색하여 LLM의 답변 정확도를 높이는 기술"},
            {"name": "Vector Database", "desc": "텍스트를 임베딩 벡터로 저장하여 유사도 검색을 수행하는 DB"},
            {"name": "LangChain", "desc": "LLM 애플리케이션 개발을 위한 프레임워크"},
            {"name": "Hallucination", "desc": "AI가 사실이 아닌 정보를 생성하는 오류 현상"},
            {"name": "LLM", "desc": "대규모 언어 모델"}
        ],
        "relations": [
            ("RAG", "Hallucination", "MITIGATES"),
            ("Vector Database", "RAG", "USED_IN"),
            ("LangChain", "RAG", "ENABLES"),
        ]
    },
    {
        "title": "NVIDIA H100 GPU Shortages: Impact on Generative AI",
        "title_ko": "엔비디아 H100 품귀 현상: 생성형 AI 시장에 미치는 영향",
        "url": "https://chip-daily.com/nvidia-h100",
        "summary_ko": "생성형 AI 붐으로 인해 엔비디아 H100 칩셋의 수요가 폭발하여 공급 부족이 지속되고 있습니다. 빅테크 기업들은 자체 칩 개발에 나섰으며, 클라우드 비용이 상승하고 있습니다. 하드웨어 병목 현상이 AI 발전 속도를 늦출 수 있다는 우려가 나옵니다.",
        "concepts": [
            {"name": "NVIDIA", "desc": "AI 컴퓨팅의 90%를 점유한 GPU 설계 기업"},
            {"name": "H100", "desc": "엔비디아의 최신 AI 트레이닝용 고성능 GPU"},
            {"name": "Generative AI", "desc": "텍스트, 이미지 등을 생성하는 인공지능 기술"},
            {"name": "Semiconductor", "desc": "반도체"},
            {"name": "Cloud Computing", "desc": "인터넷을 통해 컴퓨팅 리소스를 제공하는 기술"}
        ],
        "relations": [
            ("NVIDIA", "H100", "PRODUCES"),
            ("H100", "Generative AI", "ENABLES"),
            ("Semiconductor", "H100", "IS_A_TYPE_OF"),
        ]
    },
    {
        "title": "Understanding Transformer Architecture: Attention is All You Need",
        "title_ko": "트랜스포머 아키텍처 이해하기: Attention 메커니즘의 혁명",
        "url": "https://ai-research.org/transformer",
        "summary_ko": "구글이 발표한 트랜스포머 모델은 현대 NLP의 기초가 되었습니다. Self-Attention 메커니즘을 통해 문맥을 파악하며, BERT와 GPT 시리즈의 기반이 되었습니다. 병렬 처리가 가능하여 학습 속도가 획기적으로 빨라졌습니다.",
        "concepts": [
            {"name": "Transformer", "desc": "Attention 메커니즘을 사용하는 딥러닝 모델 아키텍처"},
            {"name": "Attention Mechanism", "desc": "입력 데이터의 중요 부분에 가중치를 두는 기술"},
            {"name": "BERT", "desc": "구글이 개발한 양방향 언어 모델"},
            {"name": "GPT", "desc": "OpenAI가 개발한 생성형 사전 학습 트랜스포머"},
            {"name": "NLP", "desc": "자연어 처리"}
        ],
        "relations": [
            ("Attention Mechanism", "Transformer", "PART_OF"),
            ("Transformer", "BERT", "USED_IN"),
            ("Transformer", "GPT", "USED_IN"),
            ("GPT", "Generative AI", "IS_A_TYPE_OF"),
        ]
    },
    # --- Frontend ---
    {
        "title": "Next.js 14 App Router: A Paradigm Shift in React",
        "title_ko": "Next.js 14 앱 라우터: 리액트 개발의 패러다임 전환",
        "url": "https://frontend-mastery.com/nextjs-14",
        "summary_ko": "Next.js 14는 리액트 서버 컴포넌트(RSC)를 기본으로 도입하여 성능을 최적화했습니다. 클라이언트와 서버 간의 경계가 모호해지며, 데이터 페칭 로직이 컴포넌트 내부로 이동했습니다. 초기 로딩 속도와 SEO가 크게 개선되었습니다.",
        "concepts": [
            {"name": "Next.js", "desc": "Vercel이 만든 리액트 기반 풀스택 프레임워크"},
            {"name": "React Server Components", "desc": "서버에서 렌더링되어 클라이언트로 전송되는 컴포넌트"},
            {"name": "Server Side Rendering", "desc": "서버에서 HTML을 생성하여 보내는 방식"},
            {"name": "TypeScript", "desc": "자바스크립트에 타입을 더한 언어"},
            {"name": "SEO", "desc": "검색 엔진 최적화"}
        ],
        "relations": [
            ("React Server Components", "Next.js", "USED_IN"),
            ("Next.js", "Server Side Rendering", "ENABLES"),
            ("TypeScript", "Next.js", "USED_IN"),
        ]
    },
    {
        "title": "Why Rust is Replacing C++ in WebAssembly",
        "title_ko": "웹어셈블리 생태계에서 Rust가 C++를 대체하는 이유",
        "url": "https://wasm-weekly.io/rust-vs-cpp",
        "summary_ko": "메모리 안전성과 성능을 모두 잡은 Rust가 WebAssembly(Wasm) 컴파일 언어로 각광받고 있습니다. 브라우저에서 네이티브에 가까운 속도를 내며, 가비지 컬렉터 없이도 안전한 메모리 관리가 가능합니다. 피그마(Figma) 등 대형 프로젝트들이 도입 중입니다.",
        "concepts": [
            {"name": "Rust", "desc": "안전성과 성능을 중시하는 시스템 프로그래밍 언어"},
            {"name": "WebAssembly", "desc": "웹 브라우저에서 고성능 코드를 실행하는 바이너리 포맷"},
            {"name": "Memory Safety", "desc": "버퍼 오버플로우 등 메모리 오류를 방지하는 속성"},
            {"name": "C++", "desc": "고성능 시스템 프로그래밍 언어"},
            {"name": "Browser", "desc": "웹 브라우저"}
        ],
        "relations": [
            ("Rust", "WebAssembly", "COMPILES_TO"),
            ("Rust", "Memory Safety", "GUARANTEES"),
            ("WebAssembly", "Browser", "RUNS_ON"),
        ]
    },
    # --- DevOps ---
    {
        "title": "Kubernetes vs Docker Swarm: Orchestration Wars",
        "title_ko": "쿠버네티스 대 도커 스웜: 컨테이너 오케스트레이션 전쟁",
        "url": "https://devops-daily.com/k8s-swarm",
        "summary_ko": "컨테이너 오케스트레이션의 표준으로 쿠버네티스가 승리했습니다. 복잡하지만 강력한 확장성과 자동화 기능을 제공하여 엔터프라이즈 환경의 필수 도구가 되었습니다. 도커는 이제 런타임으로 주로 사용됩니다.",
        "concepts": [
            {"name": "Kubernetes", "desc": "구글이 오픈소스로 공개한 컨테이너 오케스트레이션 도구"},
            {"name": "Docker", "desc": "애플리케이션을 컨테이너화하는 플랫폼"},
            {"name": "Microservices", "desc": "애플리케이션을 작은 서비스 단위로 쪼개는 아키텍처"},
            {"name": "DevOps", "desc": "개발과 운영의 결합"},
            {"name": "Cloud Native", "desc": "클라우드 환경에 최적화된 애플리케이션 구축 방식"}
        ],
        "relations": [
            ("Docker", "Kubernetes", "MANAGED_BY"),
            ("Kubernetes", "Microservices", "ENABLES"),
            ("Kubernetes", "Cloud Native", "IS_A_TYPE_OF"),
        ]
    },
    {
        "title": "Terraform: Managing Infrastructure as Code",
        "title_ko": "테라폼으로 시작하는 IaC (Infrastructure as Code)",
        "url": "https://cloud-guru.com/terraform-guide",
        "summary_ko": "클라우드 리소스를 코드로 관리하는 테라폼이 인프라 자동화의 표준이 되었습니다. AWS, Azure, GCP 등 멀티 클라우드를 단일 문법으로 관리할 수 있습니다. 인프라의 버전 관리와 복구가 쉬워집니다.",
        "concepts": [
            {"name": "Terraform", "desc": "하시코프가 만든 오픈소스 IaC 도구"},
            {"name": "IaC", "desc": "인프라를 코드로 정의하고 관리하는 방식"},
            {"name": "AWS", "desc": "아마존 웹 서비스"},
            {"name": "GCP", "desc": "구글 클라우드 플랫폼"},
            {"name": "Automation", "desc": "자동화"}
        ],
        "relations": [
            ("Terraform", "IaC", "IMPLEMENTS"),
            ("Terraform", "AWS", "MANAGES"),
            ("Terraform", "GCP", "MANAGES"),
        ]
    }
]

# ---------------------------------------------------------------------------
# 2. 더미 데이터 생성 로직
# ---------------------------------------------------------------------------
def seed_dummy_data():
    print("🚀 Starting Dummy Data Seeding...")
    
    # 1. 기존 데이터 삭제 (User 테이블 제외)
    print("🧹 Cleaning up old data...")
    db.session.query(User_Collection).delete()
    db.session.query(Concept_Relation).delete()
    db.session.query(Article_Concept).delete()
    db.session.query(Concept).delete()
    db.session.query(Article).delete()
    
    # Neo4j 초기화
    try:
        neo4j_conn.execute_query("MATCH (n) DETACH DELETE n", database_="neo4j")
        # 인덱스 재생성
        neo4j_conn.execute_query(
            "CREATE INDEX concept_name_index IF NOT EXISTS FOR (c:Concept) ON (c.name)",
            database_="neo4j"
        )
        print("  ✓ MySQL & Neo4j cleaned.")
    except Exception as e:
        print(f"  ⚠️ Neo4j cleanup failed: {e}")

    # 2. 데이터 주입
    print(f"📦 Seeding {len(DUMMY_DATA)} articles...")
    
    concept_cache = {} # 이름 -> 객체 캐싱

    for article_data in DUMMY_DATA:
        # 기사 생성
        article = Article(
            title=article_data['title'],
            title_ko=article_data['title_ko'],
            original_url=article_data['url'],
            summary_ko=article_data['summary_ko']
        )
        db.session.add(article)
        db.session.flush()
        print(f"  ✓ Article: {article.title[:30]}...")

        # 개념 생성 및 연결
        for c_data in article_data['concepts']:
            c_name = c_data['name']
            c_desc = c_data['desc']
            
            # 중복 체크
            if c_name in concept_cache:
                concept = concept_cache[c_name]
            else:
                concept = Concept(name=c_name, description_ko=c_desc, real_world_examples_ko=[])
                db.session.add(concept)
                db.session.flush()
                concept_cache[c_name] = concept
                
                # Neo4j 노드 생성 (설명 포함)
                safe_desc = c_desc.replace("'", "\\'")
                neo4j_conn.execute_query(
                    f"MERGE (c:Concept {{name: '{c_name}'}}) SET c.description = '{safe_desc}'",
                    database_="neo4j"
                )

            # 기사-개념 연결
            db.session.add(Article_Concept(article_id=article.article_id, concept_id=concept.concept_id))

        # 관계 생성
        for rel in article_data.get('relations', []):
            src_name, dst_name, rel_type = rel
            
            # 캐시에 없는 개념이 있을 수 있으므로 체크 (보통은 concepts에 다 있음)
            if src_name in concept_cache and dst_name in concept_cache:
                src = concept_cache[src_name]
                dst = concept_cache[dst_name]
                
                # MySQL 관계
                db.session.add(Concept_Relation(
                    from_concept_id=src.concept_id,
                    to_concept_id=dst.concept_id,
                    relation_type=rel_type,
                    strength=5
                ))
                
                # Neo4j 관계
                neo4j_conn.execute_query(
                    f"""
                    MATCH (a:Concept {{name: '{src_name}'}})
                    MATCH (b:Concept {{name: '{dst_name}'}})
                    MERGE (a)-[:{rel_type} {{strength: 5}}]->(b)
                    """,
                    database_="neo4j"
                )

    # 최종 커밋
    try:
        db.session.commit()
        print("✅ Dummy Data Seeded Successfully!")
    except Exception as e:
        db.session.rollback()
        print(f"❌ Final Commit Failed: {e}")

if __name__ == "__main__":
    app = create_app(os.getenv('FLASK_ENV', 'development'))
    with app.app_context():
        seed_dummy_data()
    