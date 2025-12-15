import asyncio
from playwright.async_api import async_playwright, Page, Browser
from typing import Dict, List, Optional, Tuple
from urllib.parse import urljoin, urlparse
import re
from datetime import datetime



import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models import Meta, Content, Section, SectionType, Link, Image
from static_scraper import StaticScraper

class JavaScriptScraper:
    """Handles JavaScript-rendered content using Playwright"""
    
    def __init__(self):
        self.browser = None
        self.context = None
        self.static_scraper = StaticScraper()
        
    async def __aenter__(self):
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(headless=True)

        self.context = await self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            ignore_https_errors=True
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.context:
            await self.context.close()
        if self.browser:
            await self.browser.close()
        if hasattr(self, 'playwright'):
            await self.playwright.stop()
        if self.static_scraper:
            self.static_scraper.close()
    

    async def scrape(self, url: str) -> Tuple[Meta, List[Section], List[str], List[str], List[str], List[str]]:
        """Scrape a URL using JavaScript rendering"""
        try:
            page = await self.context.new_page()
            
            # Track interactions
            clicks = []
            scrolls = 0
            pages = [url]
            
            # Navigate to URL with multiple timeout strategies
            navigation_success = await self._navigate_with_fallbacks(page, url)
            
            if not navigation_success:
                await page.close()
                return Meta(), [], [], [], [], [f"JavaScript scraping failed: Navigation timeout for {url}"]
            
            # Wait for content to load
            await self._wait_for_content(page)
            
            # Perform click flows and scroll operations
            clicks, scrolls = await self._perform_interactions(page, url)
            
            # Handle pagination
            additional_pages = await self._handle_pagination(page, url)
            pages.extend(additional_pages)
            
            # Extract content
            html = await page.content()
            
            # Parse using static scraper logic
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(html, 'lxml')
            
            meta = self.static_scraper._extract_meta(soup, url)
            sections = self.static_scraper._extract_sections(soup, url)
            
            await page.close()
            
            return meta, sections, clicks, [str(scrolls)], pages, []
            
        except Exception as e:
            if 'page' in locals():
                await page.close()
            return Meta(), [], [], [], [], [f"JavaScript scraping failed: {str(e)}"]
    
    async def _navigate_with_fallbacks(self, page: Page, url: str) -> bool:
        """Try multiple navigation strategies with different timeouts"""
        strategies = [
            # Strategy 1: networkidle with longer timeout
            {'wait_until': 'networkidle', 'timeout': 45000},
            # Strategy 2: load event with medium timeout
            {'wait_until': 'load', 'timeout': 30000},
            # Strategy 3: domcontentloaded with shorter timeout
            {'wait_until': 'domcontentloaded', 'timeout': 20000},
            # Strategy 4: Just navigate without wait condition
            {'timeout': 15000}
        ]
        
        for i, strategy in enumerate(strategies):
            try:
                print(f"Trying navigation strategy {i+1}: {strategy}")
                await page.goto(url, **strategy)
                return True
            except Exception as e:
                print(f"Navigation strategy {i+1} failed: {e}")
                continue
        
        # If all strategies fail, try a basic navigation
        try:
            await page.goto(url, timeout=10000)
            return True
        except Exception as e:
            print(f"Basic navigation failed: {e}")
            return False
    
    async def _wait_for_content(self, page: Page):
        """Wait for page content to load"""
        # Try multiple strategies
        strategies = [
            lambda: page.wait_for_load_state('networkidle', timeout=10000),
            lambda: page.wait_for_selector('main, article, .content, #content', timeout=5000),
            lambda: page.wait_for_timeout(3000)  # Fallback
        ]
        
        for strategy in strategies:
            try:
                await strategy()
                return
            except:
                continue
        
        # If all strategies fail, just wait a bit
        await page.wait_for_timeout(2000)
    
    async def _perform_interactions(self, page: Page, base_url: str) -> Tuple[List[str], int]:
        """Perform click flows and scroll operations"""
        clicks = []
        scroll_count = 0
        
        # Click on tabs
        tab_clicks = await self._click_tabs(page)
        clicks.extend(tab_clicks)
        
        # Click "Load more" buttons
        load_more_clicks = await self._click_load_more(page)
        clicks.extend(load_more_clicks)
        
        # Perform scrolling
        scroll_count = await self._perform_scrolling(page)
        
        return clicks, scroll_count
    
    async def _click_tabs(self, page: Page) -> List[str]:
        """Click on tab elements"""
        clicks = []
        
        # Find tab elements
        tab_selectors = [
            '[role="tab"]',
            '.tab',
            '[data-tab]',
            'button[aria-controls]',
            '.nav-tabs a'
        ]
        
        for selector in tab_selectors:
            try:
                tabs = await page.query_selector_all(selector)
                for tab in tabs[:3]:  # Limit to 3 tabs
                    # Get tab text
                    tab_text = await tab.inner_text()
                    if tab_text.strip():
                        # Click the tab
                        await tab.click()
                        await page.wait_for_timeout(1000)  # Wait for content to change
                        clicks.append(f"Tab: {tab_text.strip()}")
                        break  # Only click one tab per selector type
            except Exception as e:
                continue
        
        return clicks
    
    async def _click_load_more(self, page: Page) -> List[str]:
        """Click 'Load more' or similar buttons"""
        clicks = []
        
        # Find load more buttons
        load_more_selectors = [
            'button:has-text("Load more")',
            'button:has-text("Show more")',
            'button:has-text("Load More")',
            'button:has-text("Show More")',
            '.load-more',
            '.show-more',
            '[data-load-more]',
            'a:has-text("Load more")',
            'a:has-text("Show more")'
        ]
        
        for selector in load_more_selectors:
            try:
                buttons = await page.query_selector_all(selector)
                for button in buttons[:2]:  # Try up to 2 buttons
                    button_text = await button.inner_text()
                    if button_text.strip():
                        await button.click()
                        await page.wait_for_timeout(2000)  # Wait for content to load
                        clicks.append(f"Load more: {button_text.strip()}")
                        break
            except Exception as e:
                continue
        
        return clicks
    
    async def _perform_scrolling(self, page: Page) -> int:
        """Perform infinite scroll"""
        scroll_count = 0
        max_scrolls = 5
        last_height = await page.evaluate('document.body.scrollHeight')
        
        while scroll_count < max_scrolls:
            # Scroll down
            await page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
            await page.wait_for_timeout(2000)  # Wait for content to load
            
            # Check if new content loaded
            new_height = await page.evaluate('document.body.scrollHeight')
            
            if new_height == last_height:
                # No new content, stop scrolling
                break
            
            last_height = new_height
            scroll_count += 1
        
        return scroll_count
    
    async def _handle_pagination(self, page: Page, base_url: str) -> List[str]:
        """Handle pagination by following next page links"""
        additional_pages = []
        
        # Find next page links
        next_selectors = [
            'a:has-text("Next")',
            'a:has-text("next")',
            'a[rel="next"]',
            '.next',
            '.pagination-next',
            'a[aria-label="Next"]'
        ]
        
        for selector in next_selectors:
            try:
                next_link = await page.query_selector(selector)
                if next_link:
                    href = await next_link.get_attribute('href')
                    if href:
                        # Make absolute URL
                        next_url = urljoin(base_url, href)
                        
                        # Navigate to next page
                        await page.goto(next_url, wait_until='networkidle', timeout=15000)
                        await page.wait_for_timeout(2000)
                        
                        additional_pages.append(next_url)
                        
                        # Try to get one more page
                        second_next = await page.query_selector(selector)
                        if second_next:
                            second_href = await second_next.get_attribute('href')
                            if second_href:
                                second_url = urljoin(next_url, second_href)
                                await page.goto(second_url, wait_until='networkidle', timeout=15000)
                                await page.wait_for_timeout(2000)
                                additional_pages.append(second_url)
                        
                        break
            except Exception as e:
                continue
        
        return additional_pages
