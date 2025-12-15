from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import uvicorn
from datetime import datetime
from typing import List, Optional
import asyncio






import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models import (
    ScrapeRequest, ScrapeResult, HealthResponse, 
    Meta, Section, Interactions, InteractionError,
    SectionType
)
from static_scraper import StaticScraper
from js_scraper import JavaScriptScraper

app = FastAPI(title="Universal Website Scraper", version="1.0.0")




# Templates and static files
templates = Jinja2Templates(directory="app/templates")
static_files = StaticFiles(directory="app/static")

# Mount static files
app.mount("/static", static_files, name="static")

# Global scraper instances
static_scraper = StaticScraper()

@app.get("/healthz", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(status="ok")

@app.get("/", response_class=HTMLResponse)
async def serve_frontend(request: Request):
    """Serve the frontend HTML"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/scrape")
async def scrape_website(request: ScrapeRequest):
    """Main scraping endpoint"""
    try:
        url = str(request.url)
        
        # Validate URL scheme
        from urllib.parse import urlparse
        parsed = urlparse(url)
        if parsed.scheme not in ['http', 'https']:
            raise HTTPException(status_code=400, detail="Only HTTP/HTTPS URLs are supported")
        
        # Try static scraping first
        static_meta, static_sections, static_errors = static_scraper.scrape(url)
        
        # Decide if we need JavaScript rendering
        needs_js = await _should_use_javascript(static_sections, static_meta)
        
        final_meta = static_meta
        final_sections = static_sections
        interactions = Interactions()
        errors = [InteractionError(message=error, phase="static") for error in static_errors]
        pages = [url]
        
        if needs_js:
            # Use JavaScript rendering
            try:
                async with JavaScriptScraper() as js_scraper:
                    js_meta, js_sections, clicks, scrolls, js_pages, js_errors = await js_scraper.scrape(url)
                    
                    # Use JS results if they have more content
                    if len(js_sections) > len(static_sections) or len(js_sections) == 0:
                        final_meta = js_meta
                        final_sections = js_sections
                    
                    # Update interactions
                    interactions = Interactions(
                        clicks=clicks,
                        scrolls=int(scrolls[0]) if scrolls else 0,
                        pages=js_pages
                    )
                    
                    # Add JS errors
                    errors.extend([InteractionError(message=error, phase="javascript") for error in js_errors])
                    pages = js_pages
                    
            except Exception as e:
                errors.append(InteractionError(message=f"JavaScript scraping failed: {str(e)}", phase="javascript"))
        

        # Ensure we have at least one section
        if not final_sections:
            # Create a minimal section if no content found

            from models import Content
            final_sections = [
                Section(
                    id="fallback-0",
                    type=SectionType.SECTION,
                    label="Page Content",
                    sourceUrl=url,
                    content=Content(
                        headings=[],
                        text='No structured content found on this page.',
                        links=[],
                        images=[],
                        lists=[],
                        tables=[]
                    ),
                    rawHtml="<div>No content found</div>",
                    truncated=False
                )
            ]
        
        # Create result
        result = ScrapeResult(
            url=url,
            scrapedAt=datetime.utcnow(),
            meta=final_meta,
            sections=final_sections,
            interactions=interactions,
            errors=errors
        )
        
        return {"result": result}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

async def _should_use_javascript(sections: List[Section], meta: Meta) -> bool:
    """Determine if JavaScript rendering should be used"""
    
    # Heuristic: Use JS if:
    # 1. Very few sections found (less than 2)
    # 2. No meaningful text content
    # 3. Missing title or description
    
    if len(sections) < 2:
        return True
    
    # Check if we have meaningful content
    total_text = sum(len(section.content.text) for section in sections)
    if total_text < 100:  # Less than 100 characters of text
        return True
    
    # Check if meta information is missing
    if not meta.title or not meta.description:
        return True
    
    return False

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
