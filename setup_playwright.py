#!/usr/bin/env python3
"""
Playwright 브라우저 설정 스크립트
교보문고 크롤링을 위한 브라우저 설치
"""

import subprocess
import sys
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def install_playwright_browsers():
    """Playwright 브라우저 설치"""
    try:
        logger.info("Installing Playwright browsers...")
        result = subprocess.run([
            sys.executable, "-m", "playwright", "install", "chromium"
        ], capture_output=True, text=True, check=True)
        
        logger.info("Playwright browsers installed successfully!")
        logger.info(result.stdout)
        
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to install Playwright browsers: {e}")
        logger.error(f"Error output: {e.stderr}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    install_playwright_browsers()
