# 크롤링 및 AI 요약 프로젝트

이 프로젝트는 두 가지 주요 스크립트를 포함합니다:

## 1. Google News AI Summarizer (`google_news_summarizer.py`)

구글 뉴스에서 "AI" 관련 기사를 검색하고, 상위 3개 기사를 Gemini 2.5 Flash로 요약하여 PDF 보고서를 생성하는 스크립트입니다.

### 기능
- 🔍 Google News에서 "AI" 키워드로 뉴스 검색
- 📰 상위 3개 기사 추출
- 🤖 Gemini 2.5 Flash API를 사용한 기사 요약
- 📄 요약된 내용을 PDF 보고서로 생성

### 실행
```bash
python google_news_summarizer.py
```

## 2. 교보문고 베스트셀러 크롤러 (`kyobobook_bestseller_scraper.py`)

교보문고 베스트셀러 페이지에서 상위 5권의 책 정보를 크롤링하고 Gemini로 요약하여 CSV로 저장하는 스크립트입니다.

### 기능
- 📚 교보문고 베스트셀러 페이지 동적 크롤링 (Playwright 사용)
- 📖 상위 5권의 책 정보 추출 (제목, 저자, 줄거리)
- 🤖 Gemini 2.5 Flash로 줄거리 요약
- 💾 CSV 파일로 결과 저장

### 크롤링 대상 요소
- **책 제목**: `<a class="prod_link line-clamp-2 font-medium text-black hover:underline fz-16 mt-2">`
- **저자 이름**: `<div class="line-clamp-2 flex overflow-hidden whitespace-normal break-all text-gray-800 fz-14 mt-1">` 내 첫 번째 텍스트
- **줄거리**: `<p class="prod_introduction fz-14 break-all font-normal text-gray-800 mt-3 line-clamp-2 max-w-[516px]">`

### 실행 방법

#### 방법 1: 자동 설치 및 실행
```bash
./run_scraper.sh
```

#### 방법 2: 수동 설치 및 실행
```bash
# 1. 패키지 설치
pip install -r requirements.txt

# 2. Playwright 브라우저 설치
python setup_playwright.py

# 3. 크롤링 실행
python kyobobook_bestseller_scraper.py
```

### 결과물
- **파일명**: `bestsellers.csv`
- **컬럼**: `["title", "author", "summary"]`
- **인코딩**: UTF-8

## 공통 설치 요구사항

### 의존성 패키지
```bash
pip install -r requirements.txt
```

### 포함된 패키지
- `google-genai>=0.3.0` - Gemini API 클라이언트
- `playwright>=1.40.0` - 동적 웹 크롤링
- `requests>=2.28.0` - HTTP 요청
- `beautifulsoup4>=4.11.0` - HTML 파싱
- `reportlab>=3.6.0` - PDF 생성

## API 키 설정

두 스크립트 모두 Gemini API 키가 필요합니다. 현재는 하드코딩되어 있지만, 보안을 위해 환경변수 사용을 권장합니다:

```python
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "your_api_key_here")
```

## 주의사항

- 웹 크롤링은 사이트 구조 변경에 따라 작동하지 않을 수 있습니다
- API 호출 제한을 고려하여 요청 간격을 조정했습니다
- 네트워크 연결과 API 키가 유효한지 확인하세요
- 크롤링 실패 시 샘플 데이터로 대체하여 동작을 계속합니다

## 문제 해결

### Playwright 관련 오류
```bash
# 브라우저 재설치
python -m playwright install chromium
```

### 인코딩 오류
- CSV 파일은 UTF-8로 저장되므로 Excel에서 열 때 인코딩을 확인하세요

### 크롤링 실패
- 네트워크 연결 확인
- 사이트 접근 가능 여부 확인
- 실패 시 샘플 데이터로 대체됩니다
