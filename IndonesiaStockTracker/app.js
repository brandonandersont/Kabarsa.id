// IDX News Analyzer Frontend JavaScript - Professional Dashboard
class IDXNewsAnalyzer {
    constructor() {
        this.initializeEventListeners();
        this.setDefaultDates();
        this.loadExistingData();
        this.initializeTags();
        this.startAutoRefresh();

    }

    initializeEventListeners() {
        // Enter key handlers for inputs
        document.getElementById('stockInput').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.addStock();
        });
        
        document.getElementById('keywordInput').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.addKeyword();
        });
    }

    setDefaultDates() {
        const today = new Date();
        const weekAgo = new Date(today.getTime() - 7 * 24 * 60 * 60 * 1000);
        
        document.getElementById('startDate').value = weekAgo.toISOString().split('T')[0];
        document.getElementById('endDate').value = today.toISOString().split('T')[0];
    }



    initializeTags() {
        this.updateTagCounts();
    }

    addStock() {
        const input = document.getElementById('stockInput');
        const symbol = input.value.trim().toUpperCase();
        
        if (symbol && !this.stockExists(symbol)) {
            this.createStockTag(symbol);
            input.value = '';
            this.updateTagCounts();
        }
    }

    removeStock(symbol) {
        const tag = document.querySelector(`#stockTags .tag:has(button[onclick*="${symbol}"])`);
        if (tag) {
            tag.remove();
            this.updateTagCounts();
        }
    }

    addKeyword() {
        const input = document.getElementById('keywordInput');
        const keyword = input.value.trim().toLowerCase();
        
        if (keyword && !this.keywordExists(keyword)) {
            this.createKeywordTag(keyword);
            input.value = '';
            this.updateTagCounts();
        }
    }

    removeKeyword(keyword) {
        const tag = document.querySelector(`#keywordTags .tag:has(button[onclick*="${keyword}"])`);
        if (tag) {
            tag.remove();
            this.updateTagCounts();
        }
    }

    stockExists(symbol) {
        const tags = document.querySelectorAll('#stockTags .tag');
        return Array.from(tags).some(tag => tag.textContent.includes(symbol));
    }

    keywordExists(keyword) {
        const tags = document.querySelectorAll('#keywordTags .tag');
        return Array.from(tags).some(tag => tag.textContent.includes(keyword));
    }

    createStockTag(symbol) {
        const container = document.getElementById('stockTags');
        const tag = document.createElement('div');
        tag.className = 'tag';
        tag.innerHTML = `
            ${symbol}
            <button class="tag-remove" onclick="app.removeStock('${symbol}')">×</button>
        `;
        container.appendChild(tag);
    }

    createKeywordTag(keyword) {
        const container = document.getElementById('keywordTags');
        const tag = document.createElement('div');
        tag.className = 'tag';
        tag.innerHTML = `
            ${keyword}
            <button class="tag-remove" onclick="app.removeKeyword('${keyword}')">×</button>
        `;
        container.appendChild(tag);
    }

    updateTagCounts() {
        const stockCount = document.querySelectorAll('#stockTags .tag').length;
        const keywordCount = document.querySelectorAll('#keywordTags .tag').length;
        
        document.getElementById('stockCount').textContent = stockCount;
        document.getElementById('keywordCount').textContent = keywordCount;
        
        // Update the active watchlist metric
        document.getElementById('activeWatchlist').textContent = stockCount;
    }

    async scrapeAndAnalyze() {
        // Validate inputs
        if (!this.validateInputs()) {
            return;
        }

        // Show loading state
        this.showLoadingState();

        try {
            const formData = this.getFormData();
            
            // Call the actual backend API
            await this.callScrapingAPI(formData);
            
            // Load and display results
            await this.loadExistingData();
            
        } catch (error) {
            console.error('Error during scraping:', error);
            this.showError('An error occurred during scraping. Please try again.');
        } finally {
            this.hideLoadingState();
        }
    }

    validateInputs() {
        const startDate = document.getElementById('startDate').value;
        const endDate = document.getElementById('endDate').value;
        const newsSources = this.getSelectedNewsSources();
        const stocks = this.getStockList();
        const keywords = this.getKeywordList();

        if (!startDate || !endDate) {
            this.showError('Please select both start and end dates.');
            return false;
        }

        if (new Date(startDate) > new Date(endDate)) {
            this.showError('Start date must be before end date.');
            return false;
        }

        if (newsSources.length === 0) {
            this.showError('Please select at least one news source.');
            return false;
        }

        // Check if at least one search parameter is provided
        if (stocks.length === 0 && keywords.length === 0) {
            this.showError('Please enter at least one stock symbol or keyword.');
            return false;
        }

        return true;
    }

    getFormData() {
        const stocks = this.getStockList();
        const keywords = this.getKeywordList();
        
        // Automatically determine search type based on what's entered
        let searchType = 'both';
        if (stocks.length > 0 && keywords.length === 0) {
            searchType = 'stocksOnly';
        } else if (stocks.length === 0 && keywords.length > 0) {
            searchType = 'keywordsOnly';
        } else if (stocks.length > 0 && keywords.length > 0) {
            searchType = 'both';
        }
        
        return {
            searchType: searchType,
            stocks: stocks,
            keywords: keywords,
            startDate: document.getElementById('startDate').value,
            endDate: document.getElementById('endDate').value,
            newsSources: this.getSelectedNewsSources()
        };
    }

    getStockList() {
        const tags = document.querySelectorAll('#stockTags .tag');
        return Array.from(tags).map(tag => tag.textContent.replace('×', '').trim());
    }

    getKeywordList() {
        const tags = document.querySelectorAll('#keywordTags .tag');
        return Array.from(tags).map(tag => tag.textContent.replace('×', '').trim());
    }

    getSelectedNewsSources() {
        const sources = [];
        if (document.getElementById('cnbc').checked) sources.push('CNBC Indonesia');
        if (document.getElementById('idn').checked) sources.push('IDN Financials');
        return sources;
    }

    async callScrapingAPI(formData) {
        try {
            // Simulate progress updates for better UX
            this.updateProgress(10, 'Connecting to news sources...');
            await this.sleep(500);
            
            this.updateProgress(25, 'Searching for relevant articles...');
            await this.sleep(500);
            
            this.updateProgress(40, 'Extracting article content...');
            await this.sleep(500);
            
            this.updateProgress(60, 'Analyzing articles...');
            await this.sleep(500);
            
            this.updateProgress(80, 'Generating summaries...');
            await this.sleep(500);
            
            const response = await fetch('http://localhost:8080/api/scrape', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(formData)
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.error || 'Failed to scrape news');
            }
            
            this.updateProgress(90, 'Saving results...');
            await this.sleep(300);
            
            const result = await response.json();
            
            this.updateProgress(100, 'Complete!');
            await this.sleep(500);
            
            if (result.articles && result.articles.length > 0) {
                // Save to localStorage for immediate display
                localStorage.setItem('idx_news_data', JSON.stringify(result.articles));
            }
            
            return result;
            
        } catch (error) {
            console.error('API Error:', error);
            throw error;
        }
    }

    sleep(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }

    async loadExistingData() {
        try {
            // Try to load from localStorage first
            const data = localStorage.getItem('idx_news_data');
            
            if (data) {
                const articles = JSON.parse(data);
                this.displayResults(articles);
                return;
            }
            
            // Try to load from API
            const response = await fetch('http://localhost:8080/api/data');
            if (response.ok) {
                const result = await response.json();
                if (result.articles && result.articles.length > 0) {
                    // Save to localStorage for future use
                    localStorage.setItem('idx_news_data', JSON.stringify(result.articles));
                    this.displayResults(result.articles);
                } else {
                    this.showNoData();
                }
            } else {
                this.showNoData();
            }
        } catch (error) {
            console.error('Error loading data:', error);
            this.showNoData();
        }
    }

    displayResults(articles) {
        if (!articles || articles.length === 0) {
            this.showNoData();
            return;
        }

        this.updateMetrics(articles);
        this.displayArticles(articles);
    }

    updateMetrics(articles) {
        const uniqueStocks = new Set(articles.map(a => a.stock).filter(s => s));
        const stockCount = this.getStockList().length;
        
        document.getElementById('totalArticles').textContent = articles.length.toLocaleString();
        document.getElementById('activeWatchlist').textContent = stockCount;
        document.getElementById('lastUpdated').textContent = 'Just now';
    }

    displayArticles(articles) {
        const container = document.getElementById('articlesContainer');
        container.innerHTML = '';

        articles.forEach(article => {
            const articleCard = this.createArticleCard(article);
            container.appendChild(articleCard);
        });
    }

    createArticleCard(article) {
        const card = document.createElement('div');
        card.className = 'article-item';
        
        const stockDisplay = article.stock || 'None';
        const keywordDisplay = article.keyword || 'None';
        
        card.innerHTML = `
            <div class="article-header">
                <h4 class="article-title">${article.title}</h4>
                <div class="article-source">${article.source}</div>
            </div>
            <div class="article-meta">
                <span><i class="fas fa-calendar"></i> ${article.date}</span>
                <span><i class="fas fa-tag"></i> ${keywordDisplay}</span>
                <div class="sentiment-indicator">
                    <i class="fas fa-gem sentiment-diamond"></i>
                    ${stockDisplay}
                </div>
            </div>
            <p class="article-content">${article.summary}</p>
            <button class="btn-read" onclick="window.open('${article.url}', '_blank')">
                <i class="fas fa-external-link-alt"></i>
                Read Original Article
            </button>
        `;
        
        return card;
    }

    showLoadingState() {
        const btn = document.querySelector('.btn-preview');
        const progressContainer = document.getElementById('progressContainer');
        
        btn.classList.add('loading');
        btn.innerHTML = '<span class="loading-spinner"></span>Processing...';
        btn.disabled = true;
        
        // Show progress bar
        progressContainer.style.display = 'block';
        this.updateProgress(0, 'Initializing scraping process...');
    }

    hideLoadingState() {
        const btn = document.querySelector('.btn-preview');
        const progressContainer = document.getElementById('progressContainer');
        
        btn.classList.remove('loading');
        btn.innerHTML = '<span class="loading-spinner"></span>Preview';
        btn.disabled = false;
        
        // Hide progress bar
        progressContainer.style.display = 'none';
    }

    updateProgress(percentage, status) {
        const progressFill = document.getElementById('progressFill');
        const progressText = document.getElementById('progressText');
        
        progressFill.style.width = percentage + '%';
        progressText.textContent = status;
    }

    showError(message) {
        // Create a simple error alert
        const alertDiv = document.createElement('div');
        alertDiv.className = 'alert alert-danger alert-dismissible fade show';
        alertDiv.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            z-index: 9999;
            max-width: 400px;
        `;
        alertDiv.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        
        document.body.appendChild(alertDiv);
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (alertDiv.parentNode) {
                alertDiv.remove();
            }
        }, 5000);
    }

    showNoData() {
        const container = document.getElementById('articlesContainer');
        container.innerHTML = `
            <div class="text-center py-5">
                <i class="fas fa-chart-bar fa-3x text-muted mb-3"></i>
                <h4 class="text-muted">No Data Available</h4>
                <p class="text-muted">Use the sidebar to scrape and analyze news articles.</p>
            </div>
        `;
    }

    // UI Interaction Methods
    setView(viewType) {
        const listBtn = document.querySelector('.view-btn:first-child');
        const gridBtn = document.querySelector('.view-btn:last-child');
        
        if (viewType === 'list') {
            listBtn.classList.add('active');
            gridBtn.classList.remove('active');
            document.getElementById('articlesContainer').className = 'list-view';
        } else {
            gridBtn.classList.add('active');
            listBtn.classList.remove('active');
            document.getElementById('articlesContainer').className = 'grid-view';
        }
    }

    setNewsTab(tabName) {
        // Remove active class from all tabs
        document.querySelectorAll('.news-tab').forEach(tab => {
            tab.classList.remove('active');
        });
        
        // Add active class to clicked tab
        event.target.classList.add('active');
        
        // Filter articles based on tab (placeholder for now)
        console.log(`Switched to ${tabName} tab`);
    }

    refreshNews() {
        this.loadExistingData();
        
        // Update last updated time
        document.getElementById('lastUpdated').textContent = 'Just now';
        
        // Show refresh animation
        const refreshBtn = document.querySelector('.btn-refresh i');
        refreshBtn.style.transform = 'rotate(360deg)';
        refreshBtn.style.transition = 'transform 0.5s ease';
        
        setTimeout(() => {
            refreshBtn.style.transform = 'rotate(0deg)';
        }, 500);
    }

    startAutoRefresh() {
        // Update "Last Updated" every minute
        setInterval(() => {
            const lastUpdated = document.getElementById('lastUpdated');
            const currentText = lastUpdated.textContent;
            
            if (currentText === 'Just now') {
                lastUpdated.textContent = '1m ago';
            } else if (currentText === '1m ago') {
                lastUpdated.textContent = '2m ago';
            } else if (currentText === '2m ago') {
                lastUpdated.textContent = '3m ago';
            } else {
                const minutes = parseInt(currentText) + 1;
                lastUpdated.textContent = `${minutes}m ago`;
            }
        }, 60000);
    }


}

// Global functions for onclick handlers
function addStock() {
    app.addStock();
}

function removeStock(symbol) {
    app.removeStock(symbol);
}

function addKeyword() {
    app.addKeyword();
}

function removeKeyword(keyword) {
    app.removeKeyword(keyword);
}

function scrapeAndAnalyze() {
    app.scrapeAndAnalyze();
}

function setView(viewType) {
    app.setView(viewType);
}

function setNewsTab(tabName) {
    app.setNewsTab(tabName);
}

function refreshNews() {
    app.refreshNews();
}

function toggleDropdown() {
    const dropdown = document.getElementById('sortOptions');
    const arrow = document.getElementById('dropdownArrow');
    
    dropdown.classList.toggle('show');
    
    if (dropdown.classList.contains('show')) {
        arrow.style.transform = 'rotate(180deg)';
    } else {
        arrow.style.transform = 'rotate(0deg)';
    }
}

function selectSort(option) {
    const selectedSpan = document.getElementById('selectedSort');
    const dropdown = document.getElementById('sortOptions');
    const arrow = document.getElementById('dropdownArrow');
    
    // Update selected text
    selectedSpan.textContent = option;
    
    // Update selected option styling
    document.querySelectorAll('.dropdown-option').forEach(opt => {
        opt.classList.remove('selected');
        if (opt.textContent === option) {
            opt.classList.add('selected');
        }
    });
    
    // Close dropdown
    dropdown.classList.remove('show');
    arrow.style.transform = 'rotate(0deg)';
    
    // Handle the sort logic here
    console.log(`Sorting by: ${option}`);
}

// Close dropdown when clicking outside
document.addEventListener('click', function(event) {
    const dropdown = document.getElementById('sortOptions');
    const dropdownSelect = document.querySelector('.dropdown-select');
    
    if (!dropdownSelect.contains(event.target) && !dropdown.contains(event.target)) {
        dropdown.classList.remove('show');
        document.getElementById('dropdownArrow').style.transform = 'rotate(0deg)';
    }
});



// Initialize the application when the page loads
let app;
document.addEventListener('DOMContentLoaded', () => {
    app = new IDXNewsAnalyzer();
});
