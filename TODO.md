# Universal Website Scraper - Implementation Plan

## Project Overview
Build a universal website scraper MVP with:
- Backend: FastAPI with static and JS rendering
- Frontend: Simple HTML/JS interface
- Features: Click flows, scroll/pagination depth ≥3, section-aware JSON output

## Implementation Steps

### 1. Project Setup & Dependencies
- [ ] Create requirements.txt with all dependencies
- [ ] Create run.sh script for easy startup
- [ ] Set up project structure

### 2. Backend Implementation
- [ ] Create FastAPI app structure
- [ ] Implement GET /healthz endpoint
- [ ] Implement POST /scrape endpoint with request/response schemas
- [ ] Create static scraping module (httpx + beautifulsoup4)
- [ ] Create JS rendering module (Playwright)
- [ ] Implement section parsing and content extraction
- [ ] Implement click flows and scroll/pagination logic
- [ ] Add noise filtering and error handling

### 3. Frontend Implementation
- [ ] Create HTML template with input form
- [ ] Add JavaScript for API interaction
- [ ] Implement loading states and error handling
- [ ] Create section display with accordion view
- [ ] Add JSON download functionality

### 4. Documentation
- [ ] Create README.md with setup instructions
- [ ] Create design_notes.md with technical decisions
- [ ] Create capabilities.json with feature flags
- [ ] Add test URLs and limitations

### 5. Testing & Validation
- [ ] Test with static URLs (Wikipedia, MDN)
- [ ] Test with JS-heavy URLs (Vercel, MUI)
- [ ] Test with pagination URLs (Hacker News)
- [ ] Validate JSON schema compliance
- [ ] Test frontend functionality

## Technical Decisions
- **Backend**: FastAPI for modern async support and automatic API docs
- **HTML Parsing**: BeautifulSoup4 for robust parsing and flexibility
- **JS Rendering**: Playwright for reliable browser automation
- **Frontend**: Simple HTML/CSS/JS served by FastAPI
- **Section Grouping**: Use landmarks (header, nav, main, section, footer) + headings
- **JS Fallback**: Heuristic based on content richness and DOM structure
