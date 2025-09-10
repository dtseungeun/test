#!/bin/bash

echo "🚀 교보문고 베스트셀러 크롤링 시작"
echo "=================================="

# 1. 패키지 설치
echo "📦 필요한 패키지 설치 중..."
pip install -r requirements.txt

# 2. Playwright 브라우저 설치
echo "🌐 Playwright 브라우저 설치 중..."
python setup_playwright.py

# 3. 크롤링 실행
echo "📚 크롤링 시작..."
python kyobobook_bestseller_scraper.py

echo "✅ 작업 완료!"
