# 1. 기본 이미지
FROM python:3.11-slim

# 2. 작업 디렉토리 설정
WORKDIR /app

# 3. 의존성 설치
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN apt-get update && apt-get install -y default-mysql-client iputils-ping && rm -rf /var/lib/apt/lists/*

# 4. 앱 코드 전체 복사 (app/, etl/, entrypoint.sh 등)
COPY . .

# 5. [핵심] entrypoint.sh에 실행 권한 부여 (이미지 빌드 시 확정)
RUN chmod +x /app/entrypoint.sh

# 6. 포트 및 실행 명령
EXPOSE 8000

# ENTRYPOINT를 설정하면 컨테이너 시작 시 무조건 이 스크립트가 실행됩니다.
ENTRYPOINT ["/app/entrypoint.sh"]

# CMD는 entrypoint.sh의 마지막 줄 exec "$@" 에 의해 실행됩니다.
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:8000", "app:create_app()"]
