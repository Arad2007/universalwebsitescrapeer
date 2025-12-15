# Universal Website Scraper

A comprehensive web scraping tool that can handle both static and JavaScript-rendered websites with advanced interaction capabilities.

## Features

- **Static Scraping**: Fast HTML parsing with BeautifulSoup4
- **JavaScript Rendering**: Playwright-powered browser automation
- **Smart Fallback**: Automatically switches to JS rendering when needed
- **Click Flows**: Tab navigation and "Load more" button detection
- **Deep Scraping**: Infinite scroll and pagination support (depth ≥3)
- **Structured Output**: Section-aware JSON with comprehensive metadata
- **Noise Filtering**: Cookie banners and popups automatically filtered

## Tech Stack

- **Backend**: FastAPI with async support
- **Static Scraping**: httpx + BeautifulSoup4
- **JS Rendering**: Playwright (Chromium)
- **Frontend**: HTML/CSS/JavaScript with Jinja2 templates
- **Server**: uvicorn

## Quick Start

### Prerequisites

- Python 3.10+
- Internet connection for package installation

### Installation & Running

1. **Clone and navigate to project**:
   ```bash
   cd universalwebsiteviewer
   ```

2. **Run the application**:
   ```bash
   chmod +x run.sh
   ./run.sh
   ```

This script will:
- Create a virtual environment
- Install all dependencies
- Install Playwright Chromium browser
- Start the server on http://localhost:8000

### Manual Setup (Alternative)

If you prefer manual setup:

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

# Run the server
cd app
python main.py
```

## API Endpoints

### Health Check
```bash
GET /healthz
```
Returns: `{"status": "ok"}`

### Scrape Website
```bash
POST /scrape
Content-Type: application/json

{
  "url": "https://example.com"
}
```

## Testing URLs

The following URLs were used for development and testing:

### Static/Largely Static Pages
- **Wikipedia - Artificial Intelligence**: https://en.wikipedia.org/wiki/Artificial_intelligence
  - *Testing*: Rich text content, structured headings, navigation
- **MDN JavaScript Documentation**: https://developer.mozilla.org/en-US/docs/Web/JavaScript
  - *Testing*: Technical documentation, code blocks, complex layouts

### JavaScript-Rendered Pages
- **Vercel**: https://vercel.com/
  - *Testing*: JS-heavy marketing page with tabs, dynamic content
- **MUI Tabs Component**: https://mui.com/material-ui/react-tabs/
  - *Testing*: Tab interactions, component documentation
- **Next.js Documentation**: https://nextjs.org/docs
  - *Testing*: Large JS-heavy documentation site

### Pagination & Infinite Scroll
- **Hacker News**: https://news.ycombinator.com/
  - *Testing*: Pagination to depth 3, "More" links, list content
- **Dev.to JavaScript**: https://dev.to/t/javascript
  - *Testing*: Infinite scroll, pagination, article lists
- **Unsplash Nature**: https://unsplash.com/s/photos/nature
  - *Testing*: Infinite scroll with images, dynamic loading

## Frontend Usage

1. Open http://localhost:8000 in your browser
2. Enter a URL in the input field
3. Click "Scrape Website"
4. View the extracted sections in an organized list
5. Expand any section to see detailed content
6. Download the full JSON output

## Response Format

The scraping API returns a structured JSON response:

```json
{
  "result": {
    "url": "https://example.com",
    "scrapedAt": "2025-11-13T00:00:00Z",
    "meta": {
      "title": "Page Title",
      "description": "Meta description",
      "language": "en",
      "canonical": "https://example.com"
    },
    "sections": [
      {
        "id": "hero-0",
        "type": "hero",
        "label": "Hero Section",
        "sourceUrl": "https://example.com",
        "content": {
          "headings": ["Welcome"],
          "text": "Main content...",
          "links": [{"text": "Get Started", "href": "https://example.com/get-started"}],
          "images": [{"src": "https://example.com/img.png", "alt": "Hero"}],
          "lists": [["Item 1", "Item 2"]],
          "tables": []
        },
        "rawHtml": "<section>...</section>",
        "truncated": true
      }
    ],
    "interactions": {
      "clicks": ["button[aria-controls='features']"],
      "scrolls": 3,
      "pages": ["https://example.com", "https://example.com/?page=2"]
    },
    "errors": []
  }
}
```

## Known Limitations

1. **Rate Limiting**: The scraper respects robots.txt but doesn't implement rate limiting
2. **Authentication**: Cannot handle login-required pages or authenticated content
3. **File Downloads**: Cannot scrape file downloads or binary content
4. **Cross-Origin**: Limited to single-domain scraping for security
5. **Heavy JS Sites**: Very complex JS sites may require manual timeout adjustments
6. **Cloudflare Protection**: Some sites with advanced bot protection may block requests

## Architecture

The scraper follows a multi-stage approach:

1. **Static Analysis**: Quick HTML fetch and parsing
2. **Content Assessment**: Heuristic evaluation of content richness
3. **Fallback Decision**: Automatic JS rendering if needed
4. **Interaction Execution**: Click flows, scrolling, pagination
5. **Content Extraction**: Structured parsing into sections
6. **Response Generation**: JSON output with metadata

## Performance

- **Static pages**: ~2-5 seconds
- **JS-heavy pages**: ~10-30 seconds (depending on complexity)
- **Memory usage**: ~50-200MB per scrape
- **Concurrent requests**: Limited to prevent resource exhaustion

## Error Handling

The scraper gracefully handles various error conditions:

- Network timeouts
- Invalid URLs
- JavaScript execution failures
- Content parsing errors
- Browser automation issues

All errors are logged in the `errors` array of the response.

## Development

### Project Structure
```
├── app/
│   ├── main.py              # FastAPI application
│   ├── models.py            # Pydantic schemas
│   ├── static_scraper.py    # Static HTML scraping
│   ├── js_scraper.py        # JavaScript rendering
│   ├── templates/           # Frontend templates
│   └── static/              # Static assets
├── requirements.txt         # Python dependencies
├── run.sh                   # Startup script
├── README.md               # This file
├── design_notes.md         # Technical documentation
└── capabilities.json       # Feature flags
```

### Testing

To test the scraper:

```bash
# Test health endpoint
curl http://localhost:8000/healthz

# Test with a simple page
curl -X POST http://localhost:8000/scrape \
  -H "Content-Type: application/json" \
  -d '{"url": "https://httpbin.org/html"}'
```

## License

This project is for educational and development purposes.
