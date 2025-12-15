# Design Notes

## Static vs JS Fallback
- **Strategy**: Static-first approach with intelligent fallback
  - Attempt static scraping using httpx + BeautifulSoup4
  - If content appears insufficient (less than 2 sections, <100 characters of text, or missing title/description), automatically fall back to JavaScript rendering
  - Use Playwright to render JS content and extract the same structured data

## Wait Strategy for JS
- [x] Network idle
- [x] Fixed sleep  
- [x] Wait for selectors
- **Details**: 
  - Primary: Wait for 'networkidle' state with 30-second timeout
  - Fallback 1: Wait for main content selectors ('main, article, .content, #content') with 5-second timeout
  - Fallback 2: Fixed 3-second sleep to allow content rendering
  - Ultimate fallback: 2-second additional sleep if all strategies fail

## Click & Scroll Strategy
- **Click flows implemented**:
  - Tab navigation: `[role="tab"]`, `.tab`, `[data-tab]`, `button[aria-controls]`, `.nav-tabs a`
  - Load more buttons: `button:has-text("Load more")`, `button:has-text("Show more")`, `.load-more`, `.show-more`, `[data-load-more]`
- **Scroll / pagination approach**:
  - Infinite scroll: Scroll to bottom and wait for new content, repeat up to 5 times
  - Pagination: Follow "Next" links using selectors like `a:has-text("Next")`, `a[rel="next"]`, `.next`
- **Stop conditions**:
  - Maximum 5 scroll operations
  - Maximum 3 tabs clicked
  - Maximum 2 "Load more" clicks
  - Maximum 3 pagination pages
  - 30-second timeout for navigation
  - 15-second timeout for each pagination step

## Section Grouping & Labels
- **How you group DOM into sections**:
  - Primary: HTML landmarks (`<header>`, `<nav>`, `<main>`, `<section>`, `<article>`, `<footer>`)
  - Secondary: Heading-based sections (`<h1>`, `<h2>`, `<h3>`) and their following content
  - Sort sections by document position
  - Limit to 20 sections maximum to prevent excessive parsing
- **How you derive section `type` and `label`**:
  - **Type detection**:
    - `<header>` → `hero`
    - `<nav>` → `nav`  
    - `<footer>` → `footer`
    - `<section>`, `<article>` → `section`
    - Pattern matching for special types:
      - `faq`, `question` → `faq`
      - `pricing`, `price`, `cost` → `pricing`
      - `list`, `grid` → `list` or `grid`
      - Headings (`<h1>`, `<h2>`, `<h3>`) → `section`
      - Default → `unknown`
  - **Label generation**:
    - Primary: Use heading text (`<h1>`, `<h2>`, `<h3>`, `<h4>`, `<h5>`, `<h6>`)
    - Secondary: Use `aria-label` or `title` attributes
    - Fallback: First 5-7 words of section text
    - Ultimate fallback: Element tag name capitalized

## Noise Filtering & Truncation
- **What you filter out**:
  - Cookie banners: Elements with classes/IDs containing 'cookie', 'consent', 'gdpr'
  - Newsletter popups: Elements with classes/IDs containing 'newsletter', 'popup', 'modal'
  - Navigation menus: Only extract link text and URLs, don't treat as main content
  - Footer links: Included but deprioritized in section ordering
- **How you truncate `rawHtml` and set `truncated`**:
  - Limit raw HTML to 2000 characters maximum
  - Set `truncated: true` if original HTML exceeds 2000 characters
  - Truncation preserves element structure for readability
  - No truncation for shorter content (`truncated: false`)

## Meta Information Extraction
- **Title**: Extract from `<title>` tag, fallback to `<meta property="og:title">`
- **Description**: Extract from `<meta name="description">`, fallback to `<meta property="og:description">`
- **Language**: Extract from `<html lang="...">`, fallback to 'en' heuristic
- **Canonical**: Extract from `<link rel="canonical">`, default to null if missing

## Content Extraction Strategy
- **Text**: Extract from `<p>`, `<div>`, `<span>` elements, excluding interactive content
- **Links**: Extract all `<a>` tags with href attributes, convert to absolute URLs
- **Images**: Extract all `<img>` tags with src and alt attributes
- **Lists**: Extract `<ul>` and `<ol>` lists as arrays of strings
- **Tables**: Extract `<table>` content as 2D arrays (rows × columns)
- **Headings**: Extract all heading levels (`<h1>` to `<h6>`) as string arrays

## Error Handling Philosophy
- **Graceful degradation**: Always return partial results rather than failing completely
- **Error categorization**: Phase-based error reporting (static, javascript, parse, network)
- **Timeout handling**: Reasonable timeouts prevent infinite hanging
- **Resource management**: Limit concurrent operations and cleanup browser resources

## Performance Considerations
- **Static first**: Most pages are static, so avoid expensive browser automation when possible
- **Content-based decisions**: Heuristic evaluation prevents unnecessary JS rendering
- **Resource limits**: Maximum section count, scroll operations, and pagination depth
- **Memory management**: Browser contexts are properly closed after use
- **Network efficiency**: Reuse HTTP sessions for static requests

## Security & Ethics
- **Same-origin policy**: Limit scraping to single domain for security
- **Respect robots.txt**: Implicit through respectful request patterns
- **User agent**: Use realistic browser user agent for compatibility
- **Rate limiting**: Basic throttling through reasonable timeouts
- **Data handling**: No persistent storage, all processing is ephemeral
