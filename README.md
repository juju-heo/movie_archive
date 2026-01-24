# 영화 평점 관리 웹사이트

MySQL과 Python Flask를 연결하여 만든 영화 평점 관리 시스템입니다.

## 📋 프로젝트 개요

웹 브라우저에서 영화 정보를 입력하면 MySQL 데이터베이스에 저장되고, 저장된 데이터를 표 형식으로 화면에 표시하는 웹 애플리케이션입니다.

## 🗄️ 데이터베이스 정보

- **데이터베이스 이름**: `movie_db`
- **테이블 이름**: `reviews`
- **사용자**: `root`
- **비밀번호**: `1025`

### 테이블 구조

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| id | INT (AUTO_INCREMENT) | 고유 번호 (자동 증가) |
| title | VARCHAR(200) | 영화 제목 |
| director | VARCHAR(100) | 감독 |
| rating | INT | 평점 (1-5) |
| platform | VARCHAR(50) | 매체/플랫폼 |
| watch_date | DATE | 관람일 |
| comment | TEXT | 한줄평 |

## 🚀 설치 및 실행 방법

### 1. 필요한 라이브러리 설치

터미널에서 다음 명령어를 실행하세요:

```bash
pip install Flask==3.0.0
pip install mysql-connector-python==8.2.0
```

또는 `requirements.txt` 파일을 사용하여 한 번에 설치:

```bash
pip install -r requirements.txt
```

### 2. MySQL 데이터베이스 준비

MySQL이 설치되어 있고 실행 중이어야 합니다. 다음 명령어로 데이터베이스를 생성했는지 확인하세요:

```sql
CREATE DATABASE movie_db;
```

### 3. 애플리케이션 실행

터미널에서 다음 명령어를 실행하세요:

```bash
python app.py
```

### 4. 웹 브라우저에서 접속

브라우저를 열고 다음 주소로 접속하세요:

```
http://localhost:5000
```

## 📁 프로젝트 구조

```
movie_archive/
├── app.py                 # Flask 메인 애플리케이션 파일
├── requirements.txt       # 필요한 라이브러리 목록
├── README.md             # 프로젝트 설명서
└── templates/
    └── index.html        # 웹 페이지 HTML 템플릿
```

## 🔧 주요 기능

1. **영화 정보 입력**: 웹 폼을 통해 영화 제목, 감독, 평점, 매체, 관람일, 한줄평을 입력
2. **데이터베이스 저장**: 입력한 정보를 MySQL 데이터베이스에 저장
3. **리뷰 목록 조회**: 저장된 모든 영화 리뷰를 표 형식으로 화면에 표시

## 📚 학습 포인트

이 프로젝트는 다음 개념들을 학습할 수 있습니다:

- **Flask 웹 프레임워크**: Python으로 웹 서버 구축
- **MySQL 데이터베이스 연결**: Python에서 MySQL과 통신
- **SQL 쿼리 실행**: CREATE, SELECT, INSERT 문 사용
- **HTML 폼 처리**: 사용자 입력을 서버로 전송
- **템플릿 엔진**: Jinja2를 사용한 동적 HTML 생성

## 💡 코드 설명

모든 코드에는 상세한 주석이 포함되어 있습니다. 특히:

- Python 코드가 어떻게 SQL 문장으로 변환되는지
- Flask가 HTTP 요청을 어떻게 처리하는지
- 데이터베이스 연결과 쿼리 실행 과정

자세한 내용은 `app.py` 파일의 주석을 참고하세요.

## ⚠️ 주의사항

- MySQL 서버가 실행 중이어야 합니다
- 데이터베이스 사용자 정보(`root` / `1025`)가 올바른지 확인하세요
- 방화벽 설정에서 5000번 포트가 열려있는지 확인하세요

## 📝 라이선스

이 프로젝트는 학습용으로 제작되었습니다.
