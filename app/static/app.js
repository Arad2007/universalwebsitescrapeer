// Universal Website Scraper - Frontend JavaScript

class ScraperUI {
    constructor() {
        this.form = document.getElementById('scrapeForm');
        this.urlInput = document.getElementById('urlInput');
        this.scrapeBtn = document.getElementById('scrapeBtn');
        this.btnText = document.getElementById('btnText');
        this.loadingSpinner = document.getElementById('loadingSpinner');
        this.statusDiv = document.getElementById('status');
        this.resultsDiv = document.getElementById('results');
        this.downloadBtn = document.getElementById('downloadBtn');
        
        this.init();
    }
    
    init() {
        this.form.addEventListener('submit', (e) => this.handleSubmit(e));
        this.downloadBtn.addEventListener('click', () => this.downloadJSON());
        
        // Pre-fill with a test URL
        this.urlInput.value = 'https://en.wikipedia.org/wiki/Artificial_intelligence';
    }
    
    async handleSubmit(e) {
        e.preventDefault();
        
        const url = this.urlInput.value.trim();
        if (!url) {
            this.showStatus('Please enter a valid URL', 'error');
            return;
        }
        
        // Validate URL format
        try {
            new URL(url);
        } catch {
            this.showStatus('Please enter a valid URL starting with http:// or https://', 'error');
            return;
        }
        
        this.setLoading(true);
        this.hideResults();
        
        try {
            const response = await fetch('/scrape', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ url: url })
            });
            
            const data = await response.json();
            
            if (response.ok) {
                this.displayResults(data.result);
                this.showStatus('Website scraped successfully!', 'success');
            } else {
                this.showStatus(`Error: ${data.detail || 'Unknown error occurred'}`, 'error');
            }
            
        } catch (error) {
            console.error('Scraping error:', error);
            this.showStatus(`Network error: ${error.message}`, 'error');
        } finally {
            this.setLoading(false);
        }
    }
    
    setLoading(loading) {
        this.scrapeBtn.disabled = loading;
        this.loadingSpinner.style.display = loading ? 'inline-block' : 'none';
        this.btnText.textContent = loading ? 'Scraping...' : 'Scrape Website';
    }
    
    showStatus(message, type) {
        this.statusDiv.textContent = message;
        this.statusDiv.className = `status ${type}`;
        this.statusDiv.style.display = 'block';
    }
    
    hideResults() {
        this.resultsDiv.style.display = 'none';
    }
    
    displayResults(result) {
        // Store result for download
        this.currentResult = result;
        
        // Display meta information
        this.displayMeta(result.meta);
        
        // Display sections
        this.displaySections(result.sections);
        
        // Display interactions
        this.displayInteractions(result.interactions);
        
        // Display errors
        this.displayErrors(result.errors);
        
        this.resultsDiv.style.display = 'block';
        
        // Scroll to results
        this.resultsDiv.scrollIntoView({ behavior: 'smooth' });
    }
    
    displayMeta(meta) {
        const metaDiv = document.getElementById('metaInfo');
        metaDiv.innerHTML = `
            <h3>📋 Page Information</h3>
            <div class="meta-grid">

                <div class="meta-item">
                    <div class="meta-label">URL</div>
                    <div class="meta-value">${this.escapeHtml(meta.canonical || this.currentResult.url)}</div>
                </div>
                <div class="meta-item">
                    <div class="meta-label">Title</div>
                    <div class="meta-value">${this.escapeHtml(meta.title || 'No title found')}</div>
                </div>
                <div class="meta-item">
                    <div class="meta-label">Language</div>
                    <div class="meta-value">${this.escapeHtml(meta.language || 'Unknown')}</div>
                </div>
                <div class="meta-item">
                    <div class="meta-label">Scraped At</div>
                    <div class="meta-value">${new Date(this.currentResult.scrapedAt).toLocaleString()}</div>
                </div>
            </div>
            ${meta.description ? `
                <div class="meta-item" style="margin-top: 15px;">
                    <div class="meta-label">Description</div>
                    <div class="meta-value">${this.escapeHtml(meta.description)}</div>
                </div>
            ` : ''}
        `;
    }
    
    displaySections(sections) {
        const sectionsDiv = document.getElementById('sections');
        
        if (sections.length === 0) {
            sectionsDiv.innerHTML = '<p>No sections found on this page.</p>';
            return;
        }
        
        let sectionsHTML = '<h3>📄 Content Sections</h3>';
        
        sections.forEach((section, index) => {
            sectionsHTML += `
                <div class="section-card">
                    <div class="section-header" onclick="this.nextElementSibling.classList.toggle('expanded'); this.querySelector('.expand-icon').textContent = this.nextElementSibling.classList.contains('expanded') ? '▼' : '▶'">
                        <div class="section-title">${this.escapeHtml(section.label)}</div>
                        <div style="display: flex; gap: 10px; align-items: center;">
                            <span class="section-type">${section.type}</span>
                            <span class="expand-icon">▶</span>
                        </div>
                    </div>
                    <div class="section-content">
                        ${this.renderSectionContent(section)}
                    </div>
                </div>
            `;
        });
        
        sectionsDiv.innerHTML = sectionsHTML;
    }
    
    renderSectionContent(section) {
        let content = '<div class="content-grid">';
        
        // Headings
        if (section.content.headings && section.content.headings.length > 0) {
            content += `
                <div class="content-item">
                    <h4>📝 Headings</h4>
                    <ul>
                        ${section.content.headings.map(heading => `<li>${this.escapeHtml(heading)}</li>`).join('')}
                    </ul>
                </div>
            `;
        }
        
        // Text
        if (section.content.text) {
            content += `
                <div class="content-item">
                    <h4>📖 Text Content</h4>
                    <p>${this.escapeHtml(section.content.text.substring(0, 500))}${section.content.text.length > 500 ? '...' : ''}</p>
                </div>
            `;
        }
        
        // Links
        if (section.content.links && section.content.links.length > 0) {
            content += `
                <div class="content-item">
                    <h4>🔗 Links (${section.content.links.length})</h4>
                    <ul>
                        ${section.content.links.slice(0, 5).map(link => 
                            `<li><a href="${this.escapeHtml(link.href)}" target="_blank">${this.escapeHtml(link.text)}</a></li>`
                        ).join('')}
                        ${section.content.links.length > 5 ? '<li>... and more</li>' : ''}
                    </ul>
                </div>
            `;
        }
        
        // Images
        if (section.content.images && section.content.images.length > 0) {
            content += `
                <div class="content-item">
                    <h4>🖼️ Images (${section.content.images.length})</h4>
                    <ul>
                        ${section.content.images.slice(0, 3).map(img => 
                            `<li><strong>${this.escapeHtml(img.alt || 'No alt text')}</strong><br><small>${this.escapeHtml(img.src)}</small></li>`
                        ).join('')}
                        ${section.content.images.length > 3 ? '<li>... and more</li>' : ''}
                    </ul>
                </div>
            `;
        }
        
        // Lists
        if (section.content.lists && section.content.lists.length > 0) {
            content += `
                <div class="content-item">
                    <h4>📋 Lists (${section.content.lists.length})</h4>
                    ${section.content.lists.slice(0, 2).map(list => 
                        `<ul>${list.slice(0, 5).map(item => `<li>${this.escapeHtml(item)}</li>`).join('')}</ul>`
                    ).join('')}
                </div>
            `;
        }
        
        // Tables
        if (section.content.tables && section.content.tables.length > 0) {
            content += `
                <div class="content-item">
                    <h4>📊 Tables (${section.content.tables.length})</h4>
                    <p>Found ${section.content.tables.length} table(s) with structured data</p>
                </div>
            `;
        }
        
        content += '</div>';
        
        // Raw HTML
        if (section.rawHtml) {
            content += `
                <div class="content-item" style="margin-top: 20px;">
                    <h4>🏷️ Raw HTML ${section.truncated ? '(Truncated)' : ''}</h4>
                    <div class="raw-html">${this.escapeHtml(section.rawHtml)}</div>
                </div>
            `;
        }
        
        return content;
    }
    
    displayInteractions(interactions) {
        const interactionsDiv = document.getElementById('interactions');
        
        if (!interactions.clicks.length && !interactions.scrolls && !interactions.pages.length) {
            interactionsDiv.style.display = 'none';
            return;
        }
        
        interactionsDiv.style.display = 'block';
        
        let html = '<h3>🔄 Interactions Performed</h3>';
        
        if (interactions.clicks.length > 0) {
            html += '<div class="interaction-item"><strong>Clicks:</strong><ul>';
            interactions.clicks.forEach(click => {
                html += `<li>${this.escapeHtml(click)}</li>`;
            });
            html += '</ul></div>';
        }
        
        if (interactions.scrolls > 0) {
            html += `<div class="interaction-item"><strong>Scrolls:</strong> ${interactions.scrolls} times</div>`;
        }
        
        if (interactions.pages.length > 0) {
            html += '<div class="interaction-item"><strong>Pages Visited:</strong><ul>';
            interactions.pages.forEach(page => {
                html += `<li>${this.escapeHtml(page)}</li>`;
            });
            html += '</ul></div>';
        }
        
        interactionsDiv.innerHTML = html;
    }
    
    displayErrors(errors) {
        const errorsDiv = document.getElementById('errors');
        
        if (!errors || errors.length === 0) {
            errorsDiv.style.display = 'none';
            return;
        }
        
        errorsDiv.style.display = 'block';
        
        let html = '<h3>⚠️ Errors & Warnings</h3>';
        
        errors.forEach(error => {
            html += `
                <div class="error-item">
                    <strong>Phase:</strong> ${this.escapeHtml(error.phase)}<br>
                    <strong>Message:</strong> ${this.escapeHtml(error.message)}
                </div>
            `;
        });
        
        errorsDiv.innerHTML = html;
    }
    
    downloadJSON() {
        if (!this.currentResult) {
            this.showStatus('No data to download', 'error');
            return;
        }
        
        const dataStr = JSON.stringify(this.currentResult, null, 2);
        const dataBlob = new Blob([dataStr], {type: 'application/json'});
        
        const link = document.createElement('a');
        link.href = URL.createObjectURL(dataBlob);
        link.download = `scraped-${new Date().toISOString().split('T')[0]}.json`;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        
        this.showStatus('JSON file downloaded successfully!', 'success');
    }
    
    escapeHtml(text) {
        if (!text) return '';
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
}

// Initialize the UI when the page loads
document.addEventListener('DOMContentLoaded', () => {
    new ScraperUI();
});
