import httpx
from bs4 import BeautifulSoup
from typing import Dict, List, Optional, Tuple
from urllib.parse import urljoin, urlparse
import re
import time
from datetime import datetime




from models import Meta, Content, Section, SectionType, Link, Image

class StaticScraper:
    """Handles static HTML scraping using httpx and BeautifulSoup"""
    

    def __init__(self):
        self.session = httpx.Client(timeout=30.0, follow_redirects=True)
        
    def scrape(self, url: str) -> Tuple[Meta, List[Section], List[str]]:
        """Scrape a URL using static HTTP request"""
        try:

            # Validate URL scheme
            parsed = urlparse(url)
            if parsed.scheme not in ['http', 'https']:
                raise ValueError(f"Unsupported URL scheme: {parsed.scheme}")
            
            # Fetch HTML with redirect handling
            response = self.session.get(url)
            response.raise_for_status()
            
            # If we got a redirect response, follow it manually
            if response.status_code in [301, 302, 303, 307, 308]:
                redirect_url = response.headers.get('location')
                if redirect_url:
                    # Make it absolute
                    redirect_url = urljoin(url, redirect_url)
                    response = self.session.get(redirect_url)
                    response.raise_for_status()
            
            # Parse HTML
            soup = BeautifulSoup(response.text, 'lxml')
            
            # Extract meta information
            meta = self._extract_meta(soup, url)
            
            # Extract sections
            sections = self._extract_sections(soup, url)
            
            return meta, sections, []
            
        except Exception as e:
            # Return empty results with error info
            empty_meta = Meta()
            return empty_meta, [], [f"Static scraping failed: {str(e)}"]
    
    def _extract_meta(self, soup: BeautifulSoup, url: str) -> Meta:
        """Extract meta information from HTML"""
        title = ""
        description = ""
        language = ""
        canonical = None
        
        # Extract title
        title_tag = soup.find('title')
        if title_tag:
            title = title_tag.get_text().strip()
        
        # Also check og:title
        og_title = soup.find('meta', property='og:title')
        if og_title and og_title.get('content'):
            title = og_title['content'].strip()
        
        # Extract description
        desc_tag = soup.find('meta', attrs={'name': 'description'})
        if desc_tag:
            description = desc_tag.get('content', '').strip()
        
        # Check og:description too
        og_desc = soup.find('meta', property='og:description')
        if og_desc and og_desc.get('content'):
            description = og_desc['content'].strip()
        
        # Extract language
        html_tag = soup.find('html')
        if html_tag:
            language = html_tag.get('lang', '').strip()
        
        # If no lang attribute, try to guess from content or URL
        if not language:
            # Simple heuristic: check for common language indicators
            text_content = soup.get_text().lower()
            if any(word in text_content for word in ['the ', ' and ', ' of ']):
                language = 'en'  # Default to English
            else:
                language = 'unknown'
        
        # Extract canonical URL
        canonical_tag = soup.find('link', rel='canonical')
        if canonical_tag and canonical_tag.get('href'):
            canonical = urljoin(url, canonical_tag['href'])
        
        return Meta(
            title=title,
            description=description,
            language=language,
            canonical=canonical
        )
    
    def _extract_sections(self, soup: BeautifulSoup, url: str) -> List[Section]:
        """Extract structured sections from HTML"""
        sections = []
        
        # Find main content areas
        landmarks = soup.find_all(['header', 'nav', 'main', 'section', 'article', 'footer'])
        
        # Also find content by headings
        headings = soup.find_all(['h1', 'h2', 'h3'])
        
        # Combine and deduplicate
        content_areas = []
        seen_elements = set()
        
        # Add landmarks first
        for landmark in landmarks:
            if landmark not in seen_elements:
                content_areas.append(landmark)
                seen_elements.add(landmark)
        
        # Add heading-based sections
        for heading in headings:
            if heading not in seen_elements:
                content_areas.append(heading)
                seen_elements.add(heading)
        

        # Sort by document position (handle None sourceline values)
        def get_sort_key(element):
            if hasattr(element, 'sourceline') and element.sourceline is not None:
                return element.sourceline
            return 0  # Default position for elements without sourceline
        
        content_areas.sort(key=get_sort_key)
        
        for i, element in enumerate(content_areas[:20]):  # Limit to 20 sections
            section = self._parse_section(element, url, i)
            if section and section.content.text.strip():
                sections.append(section)
        
        # If no sections found, create a fallback section
        if not sections:
            body = soup.find('body')
            if body:
                sections.append(self._create_fallback_section(body, url))
        
        return sections
    
    def _parse_section(self, element, url: str, index: int) -> Optional[Section]:
        """Parse a single HTML element into a Section"""
        try:
            # Determine section type
            section_type = self._determine_section_type(element)
            
            # Determine label
            label = self._extract_label(element)
            
            # Extract content
            content = self._extract_content(element)
            
            # Generate ID
            section_id = f"{section_type.value}-{index}"
            
            # Get raw HTML (truncated)
            raw_html = str(element)[:2000]  # Limit to 2000 chars
            truncated = len(str(element)) > 2000
            
            return Section(
                id=section_id,
                type=section_type,
                label=label,
                sourceUrl=url,
                content=content,
                rawHtml=raw_html,
                truncated=truncated
            )
            
        except Exception as e:
            print(f"Error parsing section {index}: {e}")
            return None
    
    def _determine_section_type(self, element) -> SectionType:
        """Determine the type of section based on HTML element"""
        tag_name = element.name.lower()
        
        if tag_name in ['header']:
            return SectionType.HERO
        elif tag_name in ['nav']:
            return SectionType.NAV
        elif tag_name in ['footer']:
            return SectionType.FOOTER
        elif tag_name in ['section', 'article']:
            return SectionType.SECTION
        else:
            # Check for specific patterns
            classes = ' '.join(element.get('class', [])).lower()
            ids = element.get('id', '').lower()
            
            if any(word in classes + ids for word in ['faq', 'question']):
                return SectionType.FAQ
            elif any(word in classes + ids for word in ['pricing', 'price', 'cost']):
                return SectionType.PRICING
            elif any(word in classes + ids for word in ['list', 'grid']):
                return SectionType.LIST
            elif element.name in ['h1', 'h2', 'h3']:
                return SectionType.SECTION
            else:
                return SectionType.UNKNOWN
    
    def _extract_label(self, element) -> str:
        """Extract a human-readable label for the section"""
        # Try heading text first
        heading = element.find(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
        if heading:
            label = heading.get_text().strip()
            if label:
                return label[:50]  # Limit length
        
        # Try aria-label or title
        if element.get('aria-label'):
            return element['aria-label'][:50]
        if element.get('title'):
            return element['title'][:50]
        
        # Use element text as fallback
        text = element.get_text().strip()
        if text:
            # Take first 5-7 words
            words = text.split()[:7]
            return ' '.join(words)
        
        # Use tag name as last resort
        return element.name.title()
    
    def _extract_content(self, element) -> Content:
        """Extract structured content from an HTML element"""
        headings = []
        text_parts = []
        links = []
        images = []
        lists = []
        tables = []
        
        # Extract headings
        for heading in element.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6']):
            heading_text = heading.get_text().strip()
            if heading_text:
                headings.append(heading_text)
        
        # Extract main text (excluding links, images, lists, tables)
        for tag in ['p', 'div', 'span']:
            for elem in element.find_all(tag):
                # Skip if it contains interactive elements
                if not elem.find(['a', 'img', 'ul', 'ol', 'table']):
                    text = elem.get_text().strip()
                    if text and len(text) > 10:  # Only substantial text
                        text_parts.append(text)
        
        # Extract links
        for link in element.find_all('a', href=True):
            link_text = link.get_text().strip()
            if link_text:
                links.append(Link(text=link_text, href=link['href']))
        
        # Extract images
        for img in element.find_all('img', src=True):
            src = img.get('src', '')
            alt = img.get('alt', '')
            images.append(Image(src=src, alt=alt))
        
        # Extract lists
        for ul in element.find_all(['ul', 'ol']):
            list_items = []
            for li in ul.find_all('li'):
                item_text = li.get_text().strip()
                if item_text:
                    list_items.append(item_text)
            if list_items:
                lists.append(list_items)
        
        # Extract tables (basic implementation)
        for table in element.find_all('table'):
            table_data = []
            for row in table.find_all('tr'):
                row_data = []
                for cell in row.find_all(['td', 'th']):
                    cell_text = cell.get_text().strip()
                    row_data.append(cell_text)
                if row_data:
                    table_data.append(row_data)
            if table_data:
                tables.append(table_data)
        
        # Combine text parts
        full_text = ' '.join(text_parts)
        
        return Content(
            headings=headings,
            text=full_text,
            links=links,
            images=images,
            lists=lists,
            tables=tables
        )
    
    def _create_fallback_section(self, element, url: str) -> Section:
        """Create a fallback section when no structured content is found"""
        content = self._extract_content(element)
        
        return Section(
            id="fallback-0",
            type=SectionType.SECTION,
            label="Main Content",
            sourceUrl=url,
            content=content,
            rawHtml=str(element)[:2000],
            truncated=len(str(element)) > 2000
        )
    
    def close(self):
        """Close the HTTP session"""
        if self.session:
            self.session.close()
