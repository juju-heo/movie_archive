"""
영화 평점 관리 웹사이트 - Flask + MySQL 연동 애플리케이션
TMDB API를 활용한 실시간 영화 검색 기능 포함
학습용 주석이 포함된 코드입니다.
"""

# Flask 웹 프레임워크를 import합니다. 웹 서버를 만들고 HTTP 요청을 처리합니다.
# jsonify: Python 딕셔너리를 JSON 형식으로 변환하여 브라우저에 응답합니다.
from flask import Flask, render_template, request, redirect, url_for, jsonify

# mysql.connector는 Python에서 MySQL 데이터베이스에 연결하기 위한 공식 라이브러리입니다.
import mysql.connector

# datetime 모듈은 날짜와 시간을 처리하기 위해 사용됩니다.
from datetime import datetime

# requests 라이브러리는 Python에서 HTTP 요청을 보내기 위한 라이브러리입니다.
# 외부 API(TMDB)와 통신할 때 사용합니다.
import requests

# os 모듈은 운영체제와 상호작용하기 위한 모듈입니다.
# 환경 변수를 읽을 때 사용합니다.
import os

# python-dotenv 라이브러리는 .env 파일에서 환경 변수를 읽어오는 라이브러리입니다.
# .env 파일에 저장된 민감한 정보(API 키, 비밀번호 등)를 코드에 직접 노출하지 않고 사용할 수 있습니다.
from dotenv import load_dotenv

# ============================================
# 환경 변수 로드
# ============================================
# load_dotenv() 함수는 .env 파일을 찾아서 그 안의 내용을 환경 변수로 로드합니다.
# .env 파일 형식: KEY=VALUE (한 줄에 하나씩)
# 예: DB_PASSWORD=1025
#     TMDB_API_KEY=abc123
load_dotenv()

# Flask 애플리케이션 인스턴스를 생성합니다.
# __name__은 현재 모듈의 이름을 의미하며, Flask가 템플릿과 정적 파일을 찾는 데 사용됩니다.
app = Flask(__name__)

# ============================================
# 환경 변수에서 설정 값 가져오기
# ============================================
# os.getenv('KEY')는 환경 변수에서 해당 키의 값을 가져옵니다.
# .env 파일에 정의된 값들이 여기서 읽어집니다.
# 이렇게 하면 민감한 정보가 코드에 직접 노출되지 않아 보안이 향상됩니다.
DB_PASSWORD = os.getenv('DB_PASSWORD')
TMDB_API_KEY = os.getenv('TMDB_API_KEY')

# TMDB API의 기본 URL입니다.
# 모든 TMDB API 요청은 이 URL을 기반으로 합니다.
TMDB_BASE_URL = "https://api.themoviedb.org/3"

# TMDB 이미지 URL의 기본 경로입니다.
# 포스터 이미지를 표시할 때 이 URL 뒤에 poster_path를 붙여 사용합니다.
# w500은 이미지 너비(500px)를 의미합니다. (w200, w300, w500, original 등 선택 가능)
TMDB_IMAGE_BASE_URL = "https://image.tmdb.org/t/p/w500"


# ============================================
# 데이터베이스 연결 함수
# ============================================
def get_db_connection():
    """
    MySQL 데이터베이스에 연결하는 함수입니다.
    
    mysql.connector.connect() 함수는 다음과 같은 파라미터를 받습니다:
    - host: 데이터베이스 서버 주소 (localhost는 현재 컴퓨터를 의미)
    - user: 데이터베이스 사용자 이름
    - password: 데이터베이스 비밀번호
    - database: 연결할 데이터베이스 이름
    
    이 함수는 Python 코드에서 SQL 명령어를 실행할 수 있는 'connection' 객체를 반환합니다.
    이 객체를 통해 SQL 쿼리를 실행할 수 있습니다.
    """
    try:
        connection = mysql.connector.connect(
            host='localhost',      # MySQL 서버가 실행 중인 컴퓨터 주소
            user='root',           # 데이터베이스 사용자 이름
            password=DB_PASSWORD,  # .env 파일에서 가져온 데이터베이스 비밀번호
            database='movie_db'    # 연결할 데이터베이스 이름
        )
        return connection
    except mysql.connector.Error as err:
        # 데이터베이스 연결 실패 시 에러 메시지를 출력합니다.
        print(f"데이터베이스 연결 오류: {err}")
        return None


# ============================================
# 테이블 생성 함수 (처음 실행 시 한 번만 필요)
# ============================================
def create_table_if_not_exists():
    """
    reviews 테이블이 없으면 생성하는 함수입니다.
    
    SQL의 CREATE TABLE 문은 다음과 같은 구조로 데이터베이스에 테이블을 만듭니다:
    - title VARCHAR(200): 영화 제목 (최대 200자)
    - director VARCHAR(100): 감독 이름 (최대 100자)
    - rating FLOAT: 평점 (0.5 단위 소수점 지원)
    - platform VARCHAR(50): 매체/플랫폼 (최대 50자)
    - watch_date DATE: 관람일 (날짜 형식)
    - comment TEXT: 한줄평 (긴 텍스트)
    - poster_path VARCHAR(500): 포스터 이미지 URL (새로 추가)
    - id INT AUTO_INCREMENT PRIMARY KEY: 자동 증가하는 고유 번호
    
    cursor.execute() 메서드는 Python 문자열로 작성한 SQL 명령어를 
    MySQL 서버로 전송하여 실행합니다.
    """
    connection = get_db_connection()
    if connection:
        try:
            # cursor는 SQL 명령어를 실행하고 결과를 가져오는 객체입니다.
            # connection.cursor()를 호출하면 데이터베이스와 통신할 수 있는 커서를 생성합니다.
            cursor = connection.cursor()
            
            # SQL CREATE TABLE 문을 문자열로 작성합니다.
            # IF NOT EXISTS는 테이블이 이미 존재하면 에러 없이 넘어갑니다.
            # poster_path 컬럼을 추가하여 영화 포스터 URL을 저장할 수 있습니다.
            create_table_query = """
            CREATE TABLE IF NOT EXISTS reviews (
                id INT AUTO_INCREMENT PRIMARY KEY,
                title VARCHAR(200) NOT NULL,
                director VARCHAR(100),
                rating FLOAT,
                platform VARCHAR(50),
                watch_date DATE,
                comment TEXT,
                poster_path VARCHAR(500)
            )
            """
            
            # cursor.execute()는 작성한 SQL 문을 MySQL 서버로 전송하여 실행합니다.
            # 이 시점에서 Python 코드가 실제 SQL 명령어로 변환되어 데이터베이스에 전달됩니다.
            cursor.execute(create_table_query)
            
            # 기존 테이블에 poster_path 컬럼이 없으면 추가합니다.
            # ALTER TABLE은 기존 테이블의 구조를 변경하는 SQL 명령어입니다.
            try:
                alter_query = "ALTER TABLE reviews ADD COLUMN poster_path VARCHAR(500)"
                cursor.execute(alter_query)
                print("poster_path 컬럼이 추가되었습니다.")
            except mysql.connector.Error:
                # 이미 컬럼이 존재하면 에러가 발생하지만, 무시해도 됩니다.
                pass
            
            # rating 컬럼을 FLOAT으로 변경하여 0.5 단위 평점을 지원합니다.
            # MODIFY COLUMN은 기존 컬럼의 데이터 타입을 변경합니다.
            try:
                alter_rating_query = "ALTER TABLE reviews MODIFY COLUMN rating FLOAT"
                cursor.execute(alter_rating_query)
                print("rating 컬럼이 FLOAT으로 변경되었습니다.")
            except mysql.connector.Error:
                pass
            
            # connection.commit()은 변경사항(테이블 생성, 데이터 삽입/수정/삭제)을 
            # 데이터베이스에 영구적으로 저장합니다.
            # SELECT 문은 commit이 필요 없지만, CREATE, INSERT, UPDATE, DELETE는 commit이 필요합니다.
            connection.commit()
            
            print("테이블이 성공적으로 생성되었거나 이미 존재합니다.")
        except mysql.connector.Error as err:
            print(f"테이블 생성 오류: {err}")
        finally:
            # 작업이 끝나면 커서와 연결을 닫아야 합니다.
            # 이렇게 하지 않으면 데이터베이스 연결이 계속 열려있어 리소스가 낭비됩니다.
            cursor.close()
            connection.close()


# ============================================
# Flask 라우트: 메인 페이지 (데이터 조회 및 입력 폼)
# ============================================
@app.route('/')
def index():
    """
    메인 페이지를 표시하는 함수입니다.
    
    이 함수는 두 가지 작업을 수행합니다:
    1. 데이터베이스에서 모든 영화 리뷰를 가져와서 화면에 표시
    2. 영화 정보를 입력할 수 있는 폼을 제공
    
    Flask의 @app.route('/') 데코레이터는 웹 브라우저에서 
    'http://localhost:5000/' 주소로 접속했을 때 이 함수가 실행되도록 합니다.
    """
    # 데이터베이스에서 모든 리뷰를 가져옵니다.
    reviews = get_all_reviews()
    
    # render_template()은 templates 폴더에 있는 HTML 파일을 읽어서 
    # 변수(reviews)를 전달하고 완성된 HTML을 브라우저에 보냅니다.
    return render_template('index.html', reviews=reviews)


# ============================================
# TMDB API 영화 검색 라우트
# ============================================
@app.route('/search')
def search_movie():
    """
    TMDB API를 사용하여 영화를 검색하는 함수입니다.
    
    ====================================================================
    [학습 포인트] requests.get()이 데이터를 가져오는 과정
    ====================================================================
    
    requests.get(url, params)는 다음과 같은 과정을 거쳐 데이터를 가져옵니다:
    
    1. URL 구성: 기본 URL에 params 딕셔너리의 내용을 쿼리 스트링으로 추가합니다.
       예: "https://api.themoviedb.org/3/search/movie?api_key=xxx&query=인터스텔라&language=ko-KR"
    
    2. HTTP 요청 전송: Python이 인터넷을 통해 TMDB 서버에 GET 요청을 보냅니다.
       - GET 요청: 서버에서 데이터를 "가져오는" 요청 (읽기 전용)
       - POST 요청: 서버에 데이터를 "보내는" 요청 (쓰기/생성)
    
    3. 서버 응답 대기: TMDB 서버가 요청을 처리하고 응답을 보낼 때까지 기다립니다.
    
    4. 응답 수신: 서버가 JSON 형식의 데이터를 응답으로 보냅니다.
       JSON은 JavaScript Object Notation의 약자로, 데이터를 주고받을 때 
       사용하는 표준 텍스트 형식입니다.
    
    5. JSON 파싱: response.json()을 호출하면 JSON 텍스트가 
       Python 딕셔너리/리스트로 변환됩니다.
    
    ====================================================================
    """
    # request.args는 URL의 쿼리 파라미터를 담고 있는 딕셔너리입니다.
    # 예: /search?query=인터스텔라 → request.args.get('query') = '인터스텔라'
    query = request.args.get('query', '')
    
    # 검색어가 없으면 빈 결과를 반환합니다.
    if not query:
        return jsonify({'results': []})
    
    # TMDB API 검색 엔드포인트 URL을 구성합니다.
    # /search/movie는 영화 검색을 위한 TMDB API 경로입니다.
    search_url = f"{TMDB_BASE_URL}/search/movie"
    
    # API 요청에 필요한 파라미터들을 딕셔너리로 정의합니다.
    # 이 딕셔너리는 requests.get()의 params 인자로 전달되어 URL 쿼리 스트링이 됩니다.
    params = {
        'api_key': TMDB_API_KEY,  # TMDB에서 발급받은 API 키 (인증용)
        'query': query,            # 검색할 영화 제목
        'language': 'ko-KR',       # 한국어로 결과를 받기 위한 언어 설정
        'page': 1                  # 결과 페이지 번호 (1페이지만 가져옴)
    }
    
    try:
        # ============================================
        # [핵심] requests.get()으로 API 호출
        # ============================================
        # requests.get(url, params=params)는 다음과 같이 동작합니다:
        # 
        # 1단계: URL 생성
        #   params 딕셔너리가 URL 쿼리 스트링으로 변환됩니다.
        #   결과 URL: https://api.themoviedb.org/3/search/movie?api_key=xxx&query=인터스텔라&language=ko-KR&page=1
        #
        # 2단계: HTTP GET 요청 전송
        #   Python → 인터넷 → TMDB 서버로 요청이 전달됩니다.
        #
        # 3단계: 응답 수신
        #   TMDB 서버가 검색 결과를 JSON 형식으로 응답합니다.
        #
        # 4단계: Response 객체 생성
        #   응답 데이터가 Response 객체에 담겨 반환됩니다.
        response = requests.get(search_url, params=params)
        
        # response.status_code는 HTTP 상태 코드입니다.
        # 200: 성공, 401: 인증 실패, 404: 찾을 수 없음, 500: 서버 오류
        # raise_for_status()는 오류 상태 코드(4xx, 5xx)일 때 예외를 발생시킵니다.
        response.raise_for_status()
        
        # ============================================
        # [핵심] JSON 데이터 파싱 및 필터링
        # ============================================
        # response.json()은 JSON 텍스트를 Python 딕셔너리로 변환합니다.
        # 
        # TMDB API 응답 예시 (JSON 구조):
        # {
        #     "page": 1,
        #     "results": [
        #         {
        #             "id": 157336,
        #             "title": "인터스텔라",
        #             "original_title": "Interstellar",
        #             "release_date": "2014-11-05",
        #             "poster_path": "/gEU2QniE6E77NI6lCU6MxlNBvIx.jpg",
        #             "overview": "세계 각국의 정부와 경제가 완전히 붕괴된 미래...",
        #             "vote_average": 8.4,
        #             ...
        #         },
        #         ...
        #     ],
        #     "total_results": 1,
        #     "total_pages": 1
        # }
        data = response.json()
        
        # ============================================
        # [학습 포인트] JSON 데이터에서 원하는 정보만 필터링하기
        # ============================================
        # 
        # 1. data['results']로 검색 결과 리스트에 접근합니다.
        #    - data는 전체 응답 딕셔너리입니다.
        #    - data['results']는 영화 목록 리스트입니다.
        #
        # 2. 리스트 컴프리헨션(List Comprehension)을 사용하여 필요한 정보만 추출합니다.
        #    [새로운_딕셔너리 for 항목 in 리스트]
        #    - 각 영화(movie)에서 필요한 키만 선택하여 새 딕셔너리를 만듭니다.
        #
        # 3. 조건부 값 처리:
        #    - movie.get('key', 기본값): 키가 없으면 기본값을 반환
        #    - poster_path가 있으면 전체 URL을 만들고, 없으면 None
        #
        # 이렇게 하면 불필요한 데이터(overview, vote_count 등)를 제외하고
        # 프론트엔드에서 필요한 정보만 전달할 수 있습니다.
        movies = []
        for movie in data.get('results', []):
            # 각 영화에서 필요한 정보만 추출합니다.
            filtered_movie = {
                'id': movie.get('id'),                    # TMDB 영화 ID
                'title': movie.get('title'),              # 영화 제목 (한국어)
                'original_title': movie.get('original_title'),  # 원제
                'release_date': movie.get('release_date', ''),  # 개봉일 (YYYY-MM-DD)
                # 포스터 경로가 있으면 전체 URL을 생성하고, 없으면 None
                # TMDB는 poster_path로 "/gEU2QniE6E77NI6lCU6MxlNBvIx.jpg" 같은 
                # 상대 경로만 제공하므로 기본 URL을 앞에 붙여야 합니다.
                'poster_url': f"{TMDB_IMAGE_BASE_URL}{movie['poster_path']}" if movie.get('poster_path') else None
            }
            movies.append(filtered_movie)
        
        # jsonify()는 Python 딕셔너리를 JSON 형식의 HTTP 응답으로 변환합니다.
        # 브라우저의 JavaScript가 이 JSON을 받아서 화면에 표시합니다.
        return jsonify({'results': movies})
        
    except requests.exceptions.RequestException as e:
        # API 요청 중 오류가 발생하면 에러 메시지를 반환합니다.
        # 네트워크 오류, 타임아웃, 잘못된 API 키 등의 경우에 발생합니다.
        print(f"TMDB API 오류: {e}")
        return jsonify({'error': str(e), 'results': []})


# ============================================
# TMDB API 영화 상세 정보 조회 (감독 정보 포함)
# ============================================
@app.route('/movie/<int:movie_id>')
def get_movie_details(movie_id):
    """
    TMDB API를 사용하여 특정 영화의 상세 정보(감독 포함)를 가져오는 함수입니다.
    
    [학습 포인트] 영화 검색 API vs 영화 상세 API
    - /search/movie: 제목으로 영화를 검색하지만, 감독 정보는 포함되지 않습니다.
    - /movie/{id}/credits: 특정 영화의 출연진과 제작진(감독 포함) 정보를 제공합니다.
    
    감독 정보를 가져오려면 별도의 API 호출이 필요합니다.
    이것이 API 설계에서 흔한 패턴입니다 - 목록 조회는 간략한 정보만,
    상세 조회는 추가 정보를 제공합니다.
    """
    # credits 엔드포인트: 영화의 출연진(cast)과 제작진(crew) 정보를 제공합니다.
    credits_url = f"{TMDB_BASE_URL}/movie/{movie_id}/credits"
    
    params = {
        'api_key': TMDB_API_KEY,
        'language': 'ko-KR'
    }
    
    try:
        response = requests.get(credits_url, params=params)
        response.raise_for_status()
        data = response.json()
        
        # ============================================
        # [학습 포인트] 제작진(crew)에서 감독 찾기
        # ============================================
        # TMDB API의 credits 응답 구조:
        # {
        #     "id": 157336,
        #     "cast": [...],  # 출연진 (배우들)
        #     "crew": [       # 제작진
        #         {
        #             "job": "Director",      # 직책
        #             "name": "크리스토퍼 놀란",  # 이름
        #             "department": "Directing",
        #             ...
        #         },
        #         ...
        #     ]
        # }
        #
        # crew 배열에서 job이 "Director"인 사람을 찾아야 합니다.
        director = None
        for crew_member in data.get('crew', []):
            # job 필드가 "Director"인 사람이 감독입니다.
            if crew_member.get('job') == 'Director':
                director = crew_member.get('name')
                break  # 첫 번째 감독을 찾으면 루프 종료
        
        return jsonify({
            'director': director
        })
        
    except requests.exceptions.RequestException as e:
        print(f"TMDB API 오류 (영화 상세): {e}")
        return jsonify({'error': str(e), 'director': None})


# ============================================
# 데이터베이스에서 모든 리뷰 조회 함수
# ============================================
def get_all_reviews():
    """
    데이터베이스에서 모든 영화 리뷰를 가져오는 함수입니다.
    
    SQL의 SELECT 문은 데이터베이스에서 데이터를 조회할 때 사용합니다.
    - SELECT * FROM reviews: reviews 테이블의 모든 컬럼(*)을 가져옵니다.
    - ORDER BY id DESC: id 컬럼을 기준으로 내림차순 정렬 (최신 것이 위에)
    
    cursor.fetchall()은 SELECT 문의 결과를 모두 가져와서 
    Python의 리스트 형태로 반환합니다.
    """
    connection = get_db_connection()
    if not connection:
        return []
    
    try:
        cursor = connection.cursor()
        
        # SQL SELECT 문을 작성합니다.
        # 이 문자열이 MySQL 서버로 전송되어 실행됩니다.
        select_query = "SELECT * FROM reviews ORDER BY id DESC"
        
        # cursor.execute()로 SQL 문을 실행합니다.
        cursor.execute(select_query)
        
        # fetchall()은 SELECT 결과의 모든 행(row)을 가져옵니다.
        # 결과는 튜플의 리스트 형태로 반환됩니다.
        # 예: [(1, '인터스텔라', '크리스토퍼 놀란', 5, 'CGV', '2024-01-15', '멋진 영화', 'https://...'), ...]
        results = cursor.fetchall()
        
        # 컬럼 이름을 가져옵니다.
        column_names = [desc[0] for desc in cursor.description]
        
        # 결과를 딕셔너리 리스트로 변환하여 HTML에서 쉽게 사용할 수 있도록 합니다.
        reviews = []
        for row in results:
            review = {}
            for i, col_name in enumerate(column_names):
                review[col_name] = row[i]
            reviews.append(review)
        
        return reviews
    except mysql.connector.Error as err:
        print(f"데이터 조회 오류: {err}")
        return []
    finally:
        cursor.close()
        connection.close()


# ============================================
# Flask 라우트: 영화 정보 저장 (POST 요청 처리)
# ============================================
@app.route('/add', methods=['POST'])
def add_review():
    """
    웹 브라우저에서 전송된 영화 정보를 데이터베이스에 저장하는 함수입니다.
    
    Flask의 request 객체는 브라우저에서 전송된 데이터를 받습니다.
    - request.method: HTTP 요청 방식 (GET, POST 등)
    - request.form: POST 요청으로 전송된 폼 데이터를 담고 있는 딕셔너리
    
    SQL의 INSERT 문은 데이터베이스에 새로운 데이터를 추가할 때 사용합니다.
    - INSERT INTO reviews (컬럼1, 컬럼2, ...) VALUES (값1, 값2, ...)
    
    @app.route('/add', methods=['POST']) 데코레이터는 
    'http://localhost:5000/add' 주소로 POST 요청이 왔을 때 이 함수가 실행되도록 합니다.
    """
    # 브라우저에서 전송된 폼 데이터를 가져옵니다.
    # request.form은 HTML 폼의 input 필드 이름을 키로 하는 딕셔너리입니다.
    title = request.form.get('title')
    director = request.form.get('director')
    rating = request.form.get('rating')
    platform = request.form.get('platform')
    watch_date = request.form.get('watch_date')
    comment = request.form.get('comment')
    poster_path = request.form.get('poster_path')  # 포스터 URL 추가
    
    # 빈 문자열을 None으로 변환 (DB에 빈 값 대신 NULL 저장)
    watch_date = watch_date if watch_date else None
    rating = rating if rating else None
    poster_path = poster_path if poster_path else None
    
    # 데이터베이스에 연결합니다.
    connection = get_db_connection()
    if not connection:
        return redirect(url_for('index'))
    
    try:
        cursor = connection.cursor()
        
        # SQL INSERT 문을 작성합니다.
        # %s는 플레이스홀더(placeholder)로, 나중에 실제 값으로 대체됩니다.
        # 이렇게 하면 SQL injection 공격을 방지할 수 있습니다.
        # poster_path 컬럼을 추가하여 포스터 URL도 저장합니다.
        insert_query = """
        INSERT INTO reviews (title, director, rating, platform, watch_date, comment, poster_path)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        
        # cursor.execute()의 두 번째 인자로 튜플을 전달하면,
        # SQL 문의 %s 플레이스홀더가 순서대로 튜플의 값으로 대체됩니다.
        # 예: VALUES (%s, %s, ...) → VALUES ('인터스텔라', '크리스토퍼 놀란', ...)
        # 이 과정에서 Python의 문자열이 SQL 문자열로 변환되어 MySQL 서버로 전송됩니다.
        cursor.execute(insert_query, (title, director, rating, platform, watch_date, comment, poster_path))
        
        # INSERT, UPDATE, DELETE 같은 데이터 변경 작업은 commit()을 해야 
        # 데이터베이스에 영구적으로 저장됩니다.
        connection.commit()
        
        print(f"리뷰가 성공적으로 저장되었습니다: {title}")
    except mysql.connector.Error as err:
        print(f"데이터 저장 오류: {err}")
        # 에러 발생 시 이전 상태로 되돌립니다 (rollback).
        connection.rollback()
    finally:
        cursor.close()
        connection.close()
    
    # 데이터 저장 후 메인 페이지로 리다이렉트합니다.
    # redirect()와 url_for()를 사용하면 URL을 직접 하드코딩하지 않고 
    # Flask가 자동으로 올바른 주소를 생성합니다.
    return redirect(url_for('index'))


# ============================================
# Flask 라우트: 영화 리뷰 삭제 (DELETE 요청 처리)
# ============================================
@app.route('/delete/<int:review_id>', methods=['POST'])
def delete_review(review_id):
    """
    데이터베이스에서 특정 영화 리뷰를 삭제하는 함수입니다.
    
    [학습 포인트] DELETE 문과 WHERE 절
    - DELETE FROM 테이블명 WHERE 조건: 조건에 맞는 행을 삭제합니다.
    - WHERE 절이 없으면 테이블의 모든 데이터가 삭제되므로 주의해야 합니다!
    
    @app.route('/delete/<int:review_id>', methods=['POST'])
    - <int:review_id>는 URL에서 정수 값을 추출하여 함수의 인자로 전달합니다.
    - 예: /delete/5 → review_id = 5
    - methods=['POST']는 POST 요청만 허용합니다 (보안상 GET으로 삭제하지 않음).
    """
    connection = get_db_connection()
    if not connection:
        return redirect(url_for('index'))
    
    try:
        cursor = connection.cursor()
        
        # SQL DELETE 문을 작성합니다.
        # WHERE id = %s 조건으로 특정 ID의 리뷰만 삭제합니다.
        # %s 플레이스홀더를 사용하여 SQL injection을 방지합니다.
        delete_query = "DELETE FROM reviews WHERE id = %s"
        
        # cursor.execute()의 두 번째 인자는 튜플이어야 합니다.
        # 값이 하나여도 (review_id,)처럼 쉼표를 붙여 튜플로 만들어야 합니다.
        cursor.execute(delete_query, (review_id,))
        
        # 변경사항을 데이터베이스에 영구 저장합니다.
        connection.commit()
        
        print(f"리뷰 ID {review_id}가 성공적으로 삭제되었습니다.")
    except mysql.connector.Error as err:
        print(f"데이터 삭제 오류: {err}")
        connection.rollback()
    finally:
        cursor.close()
        connection.close()
    
    return redirect(url_for('index'))


# ============================================
# Flask 애플리케이션 실행
# ============================================
if __name__ == '__main__':
    # 애플리케이션이 처음 시작될 때 테이블이 없으면 생성합니다.
    create_table_if_not_exists()
    
    # Flask 개발 서버를 실행합니다.
    # debug=True로 설정하면 코드를 수정하면 자동으로 서버가 재시작됩니다.
    # host='0.0.0.0'은 모든 네트워크 인터페이스에서 접속을 허용합니다.
    # port=5000은 서버가 5000번 포트에서 실행됩니다.
    app.run(debug=True, host='0.0.0.0', port=5000)
