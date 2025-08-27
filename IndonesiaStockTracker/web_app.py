from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import json
from datetime import datetime, timedelta
from scraper import scrape_cnbc_indonesia, scrape_kontan, scrape_idx
from analyzer import analyze_news
from utils import save_to_csv, load_from_csv, get_stocks_count, get_keywords_count
import pandas as pd

app = Flask(__name__)
CORS(app)

# Serve static files
@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory('.', filename)

# API endpoint for scraping and analyzing news
@app.route('/api/scrape', methods=['POST'])
def api_scrape():
    try:
        data = request.get_json()
        
        # Extract parameters
        search_type = data.get('searchType', 'both')
        stocks = data.get('stocks', [])
        keywords = data.get('keywords', [])
        start_date = datetime.strptime(data.get('startDate'), '%Y-%m-%d').date()
        end_date = datetime.strptime(data.get('endDate'), '%Y-%m-%d').date()
        news_sources = data.get('newsSources', [])
        
        # Validate inputs
        if start_date > end_date:
            return jsonify({'error': 'Start date must be before end date'}), 400
            
        if not news_sources:
            return jsonify({'error': 'Please select at least one news source'}), 400
            
        if search_type in ['stocksOnly', 'both'] and not stocks:
            return jsonify({'error': 'Please enter at least one stock symbol'}), 400
            
        if search_type in ['keywordsOnly', 'both'] and not keywords:
            return jsonify({'error': 'Please enter at least one keyword'}), 400
        
        # Scrape news from each selected source
        all_scraped_news = []
        
        for source in news_sources:
            if source == "CNBC Indonesia":
                source_news = scrape_cnbc_indonesia(stocks, keywords, start_date, end_date)
            elif source == "IDN Financials":
                source_news = scrape_idx(stocks, keywords, start_date, end_date)
            else:
                continue
                
            if source_news:
                all_scraped_news.extend(source_news)
        
        if not all_scraped_news:
            return jsonify({'message': 'No matching news found', 'articles': []})
        
        # Analyze articles
        analyzed_results = []
        for article in all_scraped_news:
            result = analyze_news(article)
            analyzed_results.append(result)
        
        # Save to CSV
        save_to_csv(analyzed_results, "idx_news_summary.csv")
        
        # Return results
        return jsonify({
            'message': f'Successfully scraped and analyzed {len(analyzed_results)} articles',
            'articles': analyzed_results
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# API endpoint to get existing data
@app.route('/api/data')
def api_get_data():
    try:
        df = load_from_csv("idx_news_summary.csv")
        if df.empty:
            return jsonify({'articles': []})
        
        # Convert DataFrame to list of dictionaries
        articles = df.to_dict('records')
        return jsonify({'articles': articles})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# API endpoint to get statistics
@app.route('/api/stats')
def api_get_stats():
    try:
        df = load_from_csv("idx_news_summary.csv")
        if df.empty:
            return jsonify({
                'totalArticles': 0,
                'companiesCount': 0,
                'dateRange': '-',
                'stockCounts': [],
                'keywordCounts': []
            })
        
        # Calculate statistics
        total_articles = len(df)
        companies_count = df['stock'].nunique()
        
        # Date range
        dates = pd.to_datetime(df['date'], errors='coerce').dropna()
        if not dates.empty:
            date_range = f"{dates.min().strftime('%Y-%m-%d')} to {dates.max().strftime('%Y-%m-%d')}"
        else:
            date_range = '-'
        
        # Stock counts
        stock_counts = get_stocks_count(df)
        stock_data = stock_counts.to_dict('records') if not stock_counts.empty else []
        
        # Keyword counts
        keyword_counts = get_keywords_count(df)
        keyword_data = keyword_counts.to_dict('records') if not keyword_counts.empty else []
        
        return jsonify({
            'totalArticles': total_articles,
            'companiesCount': companies_count,
            'dateRange': date_range,
            'stockCounts': stock_data,
            'keywordCounts': keyword_data
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# API endpoint to filter data
@app.route('/api/filter')
def api_filter_data():
    try:
        selected_stocks = request.args.getlist('stocks')
        selected_keywords = request.args.getlist('keywords')
        
        df = load_from_csv("idx_news_summary.csv")
        if df.empty:
            return jsonify({'articles': []})
        
        # Apply filters
        filtered_df = df.copy()
        if selected_stocks:
            filtered_df = filtered_df[filtered_df['stock'].isin(selected_stocks)]
        if selected_keywords:
            filtered_df = filtered_df[filtered_df['keyword'].isin(selected_keywords)]
        
        # Convert to list of dictionaries
        articles = filtered_df.to_dict('records')
        return jsonify({'articles': articles})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    # Check if required files exist
    if not os.path.exists('index.html'):
        print("Warning: index.html not found. Make sure you're running from the correct directory.")
    
    # Get port from environment variable (for production) or use default
    port = int(os.environ.get('PORT', 8080))
    debug = os.environ.get('FLASK_ENV') == 'development'
    
    print("Starting IDX News Analyzer Web App...")
    print(f"Open your browser and go to: http://localhost:{port}")
    print("Press Ctrl+C to stop the server")
    
    app.run(debug=debug, host='0.0.0.0', port=port)
