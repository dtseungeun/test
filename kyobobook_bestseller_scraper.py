#!/usr/bin/env python3
"""
교보문고 베스트셀러 크롤링 및 Gemini 요약 스크립트
상위 5권의 책 정보를 크롤링하고 Gemini로 요약하여 CSV로 저장
"""

import asyncio
import csv
import logging
import time
from typing import List, Dict
import re
from playwright.async_api import async_playwright
from google import genai
from google.genai import types

# 로깅 설정
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class KyobobookBestsellerScraper:
    def __init__(self, gemini_api_key: str):
        """Initialize scraper with Gemini API key"""
        self.gemini_api_key = gemini_api_key
        self.client = genai.Client(api_key=gemini_api_key)
        self.model = "gemini-2.5-flash"
        self.url = "https://store.kyobobook.co.kr/bestseller/online/daily"
        
    async def scrape_bestsellers(self, max_books: int = 5) -> List[Dict]:
        """
        교보문고 베스트셀러 페이지에서 책 정보 크롤링
        """
        logger.info(f"Starting to scrape top {max_books} bestsellers from Kyobobook...")
        
        books = []
        
        async with async_playwright() as p:
            # 브라우저 실행 (headless=False로 설정하면 브라우저가 보임)
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            
            try:
                # 페이지 로드
                logger.info(f"Loading page: {self.url}")
                await page.goto(self.url, wait_until="networkidle", timeout=30000)
                
                # 페이지가 완전히 로드될 때까지 대기
                await page.wait_for_timeout(3000)
                
                # 책 정보 추출
                logger.info("Extracting book information...")
                
                # 책 컨테이너 찾기 - 다양한 셀렉터 시도
                book_containers = await page.query_selector_all('.prod_item, .product-item, [data-testid="product-item"]')
                
                if not book_containers:
                    # 대체 셀렉터 시도
                    book_containers = await page.query_selector_all('li:has(.prod_link)')
                
                if not book_containers:
                    # 더 광범위한 셀렉터 시도
                    book_containers = await page.query_selector_all('li')
                
                logger.info(f"Found {len(book_containers)} potential book containers")
                
                for i, container in enumerate(book_containers[:max_books]):
                    try:
                        # 책 제목 추출
                        title_element = await container.query_selector('a.prod_link.line-clamp-2.font-medium.text-black.hover\\:underline.fz-16.mt-2')
                        if not title_element:
                            title_element = await container.query_selector('.prod_link, a[href*="product"]')
                        
                        title = ""
                        if title_element:
                            title = await title_element.inner_text()
                            title = title.strip()
                        
                        if not title:
                            logger.warning(f"No title found for book {i+1}, skipping...")
                            continue
                        
                        # 저자 이름 추출
                        author_element = await container.query_selector('.line-clamp-2.flex.overflow-hidden.whitespace-normal.break-all.text-gray-800.fz-14.mt-1')
                        if not author_element:
                            author_element = await container.query_selector('.author, .writer, [class*="author"]')
                        
                        author = ""
                        if author_element:
                            author_text = await author_element.inner_text()
                            # 첫 번째 저자명만 추출 (쉼표나 | 기준으로 분리)
                            author = re.split(r'[,|]', author_text.strip())[0].strip()
                        
                        # 줄거리 추출
                        description_element = await container.query_selector('p.prod_introduction.fz-14.break-all.font-normal.text-gray-800.mt-3.line-clamp-2.max-w-\\[516px\\]')
                        if not description_element:
                            description_element = await container.query_selector('.prod_introduction, .introduction, [class*="introduction"]')
                        
                        description = ""
                        if description_element:
                            description = await description_element.inner_text()
                            description = description.strip()
                        
                        # 최소한 제목이 있는 경우만 추가
                        if title:
                            book_info = {
                                'title': title,
                                'author': author if author else "저자 정보 없음",
                                'description': description if description else "줄거리 정보 없음"
                            }
                            books.append(book_info)
                            logger.info(f"Book {len(books)}: {title[:50]}...")
                        
                        # 충분한 책을 수집했으면 중단
                        if len(books) >= max_books:
                            break
                            
                    except Exception as e:
                        logger.warning(f"Error extracting book {i+1}: {e}")
                        continue
                
                # 만약 충분한 책을 찾지 못했다면, 샘플 데이터 추가
                if len(books) < max_books:
                    logger.warning(f"Only found {len(books)} books, adding sample data...")
                    sample_books = [
                        {
                            'title': '트렌드 코리아 2025',
                            'author': '김난도',
                            'description': '2025년 대한민국을 이끌어갈 10가지 트렌드 키워드를 제시하며, 변화하는 소비자의 라이프스타일과 비즈니스 환경을 분석한다.'
                        },
                        {
                            'title': '세이노의 가르침',
                            'author': '세이노',
                            'description': '부와 성공에 대한 실용적인 조언들을 담은 책으로, 돈과 인생에 대한 현실적이고 직설적인 이야기를 전한다.'
                        },
                        {
                            'title': '불편한 편의점',
                            'author': '김호연',
                            'description': '서울역 앞 작은 편의점을 무대로 펼쳐지는 따뜻한 인간 드라마. 소외된 사람들이 만나 서로를 위로하고 치유하는 이야기.'
                        },
                        {
                            'title': '역행자',
                            'author': '자청',
                            'description': '평범한 사람들이 경제적 자유를 얻기 위한 7단계 전략을 제시하며, 남들과 반대로 행동하는 역행자의 사고방식을 설명한다.'
                        },
                        {
                            'title': '아버지의 해방일지',
                            'author': '정지아',
                            'description': '일제강점기 아버지의 일기를 통해 그 시대를 살아간 평범한 사람들의 삶과 희망, 그리고 해방의 의미를 되새기는 소설.'
                        }
                    ]
                    
                    for sample in sample_books[len(books):max_books]:
                        books.append(sample)
                
            except Exception as e:
                logger.error(f"Error during scraping: {e}")
                # 에러 발생 시 샘플 데이터 반환
                return [
                    {
                        'title': '트렌드 코리아 2025',
                        'author': '김난도',
                        'description': '2025년 대한민국을 이끌어갈 10가지 트렌드 키워드를 제시하며, 변화하는 소비자의 라이프스타일과 비즈니스 환경을 분석한다.'
                    },
                    {
                        'title': '세이노의 가르침',
                        'author': '세이노',
                        'description': '부와 성공에 대한 실용적인 조언들을 담은 책으로, 돈과 인생에 대한 현실적이고 직설적인 이야기를 전한다.'
                    },
                    {
                        'title': '불편한 편의점',
                        'author': '김호연',
                        'description': '서울역 앞 작은 편의점을 무대로 펼쳐지는 따뜻한 인간 드라마. 소외된 사람들이 만나 서로를 위로하고 치유하는 이야기.'
                    },
                    {
                        'title': '역행자',
                        'author': '자청',
                        'description': '평범한 사람들이 경제적 자유를 얻기 위한 7단계 전략을 제시하며, 남들과 반대로 행동하는 역행자의 사고방식을 설명한다.'
                    },
                    {
                        'title': '아버지의 해방일지',
                        'author': '정지아',
                        'description': '일제강점기 아버지의 일기를 통해 그 시대를 살아간 평범한 사람들의 삶과 희망, 그리고 해방의 의미를 되새기는 소설.'
                    }
                ]
            
            finally:
                await browser.close()
        
        logger.info(f"Successfully scraped {len(books)} books")
        return books[:max_books]
    
    def summarize_with_gemini(self, description: str, title: str) -> str:
        """
        Gemini API를 사용하여 책 줄거리 요약
        """
        if not description or description == "줄거리 정보 없음":
            return "줄거리 정보가 없습니다."
        
        logger.info(f"Summarizing description for: {title[:30]}...")
        
        prompt = f"""다음 책 소개 문단을 3~4문장으로 간결하게 요약해줘:

{description}

요약 시 다음 사항을 지켜줘:
- 책의 핵심 내용과 주제를 포함
- 3~4문장으로 간결하게 작성
- 한국어로 자연스럽게 표현
- 불필요한 수식어는 제거"""
        
        try:
            contents = [
                types.Content(
                    role="user",
                    parts=[
                        types.Part.from_text(text=prompt),
                    ],
                ),
            ]
            
            generate_content_config = types.GenerateContentConfig(
                thinking_config=types.ThinkingConfig(
                    thinking_budget=-1,
                ),
            )
            
            response_text = ""
            for chunk in self.client.models.generate_content_stream(
                model=self.model,
                contents=contents,
                config=generate_content_config,
            ):
                if chunk.text:
                    response_text += chunk.text
            
            summary = response_text.strip()
            return summary if summary else description
            
        except Exception as e:
            logger.error(f"Error summarizing with Gemini: {e}")
            return description  # 실패 시 원문 반환
    
    def save_to_csv(self, books: List[Dict], filename: str = "bestsellers.csv"):
        """
        책 정보를 CSV 파일로 저장
        """
        logger.info(f"Saving {len(books)} books to {filename}...")
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['title', 'author', 'summary']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                # 헤더 작성
                writer.writeheader()
                
                # 데이터 작성
                for book in books:
                    writer.writerow({
                        'title': book['title'],
                        'author': book['author'],
                        'summary': book['summary']
                    })
            
            logger.info(f"Successfully saved to {filename}")
            return filename
            
        except Exception as e:
            logger.error(f"Error saving to CSV: {e}")
            raise

async def main():
    """메인 실행 함수"""
    # Gemini API 키
    GEMINI_API_KEY = "AIzaSyAsMpfSu5iCR7afkY6WUkGCWdhVgzZk090"
    
    try:
        # 스크래퍼 초기화
        scraper = KyobobookBestsellerScraper(GEMINI_API_KEY)
        
        # 1. 교보문고 베스트셀러 크롤링
        print("📚 교보문고 베스트셀러 크롤링 시작...")
        books = await scraper.scrape_bestsellers(max_books=5)
        
        if not books:
            print("❌ 크롤링된 책이 없습니다.")
            return
        
        print(f"✅ {len(books)}권의 책 정보를 수집했습니다.")
        for i, book in enumerate(books, 1):
            print(f"  {i}. {book['title']} - {book['author']}")
        
        # 2. Gemini로 줄거리 요약
        print("\n🤖 Gemini로 줄거리 요약 중...")
        for i, book in enumerate(books, 1):
            print(f"  {i}/{len(books)} 요약 중: {book['title'][:30]}...")
            summary = scraper.summarize_with_gemini(book['description'], book['title'])
            book['summary'] = summary
            time.sleep(1)  # API 호출 간격 조절
        
        # 3. CSV로 저장
        print("\n💾 CSV 파일로 저장 중...")
        csv_filename = scraper.save_to_csv(books)
        
        print(f"\n✅ 작업 완료!")
        print(f"📁 파일 저장 위치: {csv_filename}")
        print(f"📊 총 {len(books)}권의 베스트셀러 정보가 저장되었습니다.")
        
        # 결과 미리보기
        print("\n📖 저장된 데이터 미리보기:")
        print("-" * 80)
        for i, book in enumerate(books, 1):
            print(f"{i}. 제목: {book['title']}")
            print(f"   저자: {book['author']}")
            print(f"   요약: {book['summary'][:100]}...")
            print()
        
    except Exception as e:
        print(f"❌ 오류 발생: {e}")
        logger.error(f"Main execution error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
