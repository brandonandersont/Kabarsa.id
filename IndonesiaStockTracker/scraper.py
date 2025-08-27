import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import time
import random
import re
import trafilatura
import urllib.parse


def scrape_cnbc_indonesia(stocks, keywords, start_date, end_date):
    """
    Scrape news from CNBC Indonesia related to specific stocks and keywords
    
    Args:
        stocks (list): List of stock symbols to search for
        keywords (list): List of keywords to search for
        start_date (date): Start date for news search
        end_date (date): End date for news search
        
    Returns:
        list: List of dictionaries containing article information
    """
    results = []
    
    # Handle the case of searching by stocks only
    if stocks and not keywords:
        for stock in stocks:
            search_url = f"https://www.cnbcindonesia.com/search?query={stock}"
            results.extend(search_cnbc_page(search_url, stock, "", start_date, end_date))
    
    # Handle the case of searching by keywords only
    elif keywords and not stocks:
        for keyword in keywords:
            search_url = f"https://www.cnbcindonesia.com/search?query={keyword}"
            results.extend(search_cnbc_page(search_url, "", keyword, start_date, end_date))
    
    # Handle the case of searching by both stocks and keywords
    else:
        # Build search URLs for each stock and keyword combination
        for stock in stocks:
            for keyword in keywords:
                # Construct search query for CNBC Indonesia
                search_url = f"https://www.cnbcindonesia.com/search?query={stock}+{keyword}"
                results.extend(search_cnbc_page(search_url, stock, keyword, start_date, end_date))
    
    # Remove duplicates (same URL)
    unique_results = []
    seen_urls = set()
    for article in results:
        if article['url'] not in seen_urls:
            seen_urls.add(article['url'])
            unique_results.append(article)
    
    return unique_results

def search_cnbc_page(search_url, stock, keyword, start_date, end_date):
    # For specific stock tickers like ITMG, enhance search by adding common prefixes in news articles
    if stock and stock == "ITMG":
        search_url = f"https://www.cnbcindonesia.com/search?query=Indo+Tambangraya+Megah+{stock}"
    """
    Search a specific CNBC Indonesia page for articles
    
    Args:
        search_url (str): URL to search
        stock (str): Stock symbol (may be empty)
        keyword (str): Keyword (may be empty)
        start_date (date): Start date for news search
        end_date (date): End date for news search
        
    Returns:
        list: List of dictionaries containing article information
    """
    results = []
    
    try:
        # Send request with proper headers to avoid being blocked
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive'
        }
        response = requests.get(search_url, headers=headers)
        response.raise_for_status()
        
        # Parse the HTML content
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Find article elements on the page
        articles = soup.select('article') or soup.select('.media')
        
        # Process each article
        for article in articles:
            try:
                # Extract article link
                link_elem = article.find('a')
                if not link_elem:
                    continue
                
                # Get href attribute safely
                url = None
                if hasattr(link_elem, 'attrs') and 'href' in link_elem.attrs:
                    url = link_elem.attrs['href']
                
                if not url:
                    continue
                    
                # Handle relative URLs
                if isinstance(url, str) and not url.startswith('http'):
                    url = 'https://www.cnbcindonesia.com' + url
                
                # Extract article title
                title_elem = article.find('h2') or article.find('h3') or article.find('h4')
                if not title_elem:
                    continue
                title = title_elem.text.strip()
                
                # Extract article date - try multiple selectors
                date_elem = (
                    article.select_one('.date') or 
                    article.select_one('.time') or 
                    article.select_one('.article-date') or
                    article.select_one('.tanggal')
                )
                
                if date_elem:
                    date_text = date_elem.text.strip()
                    try:
                        # Parse Indonesian date format
                        date = parse_indonesian_date(date_text)
                    except Exception as e:
                        print(f"Error parsing date {date_text}: {e}")
                        # If parsing fails, use current date
                        date = datetime.now().strftime('%Y-%m-%d')
                else:
                    # If no date found, we'll look for it in the article content later
                    date = None
                
                # Convert date string to date object for comparison
                if date:
                    article_date = datetime.strptime(date, '%Y-%m-%d').date()
                else:
                    # Temporarily set to current date for filtering, we'll update it when fetching content
                    article_date = datetime.now().date()
                    date = datetime.now().strftime('%Y-%m-%d')
                
                # Fetch article content and actual publication date
                article_content, article_pub_date = fetch_article_content(url, headers)
                
                # Use the publication date from article page or URL
                if article_pub_date:
                    # Use the accurate publication date we extracted
                    date = article_pub_date
                    # Convert to datetime for range filtering
                    try:
                        article_date = datetime.strptime(date, '%Y-%m-%d').date()
                    except:
                        # If conversion fails, keep using the current date
                        pass
                        
                # Check if article date is within range
                if start_date <= article_date <= end_date:
                    # Add to results
                    results.append({
                        'stock': stock,
                        'keyword': keyword,
                        'title': title,
                        'date': date,
                        'url': url,
                        'source': 'CNBC Indonesia',
                        'content': article_content
                    })
            except Exception as e:
                print(f"Error processing article: {e}")
        
        # Add delay to avoid rate limiting
        time.sleep(random.uniform(1.0, 3.0))
        
    except Exception as e:
        search_info = f"{stock}"
        if keyword:
            search_info += f" + {keyword}"
        print(f"Error scraping {search_info}: {e}")
    
    return results

def scrape_kontan(stocks, keywords, start_date, end_date):
    """
    Scrape news from Kontan.co.id related to specific stocks and keywords
    
    Args:
        stocks (list): List of stock symbols to search for
        keywords (list): List of keywords to search for
        start_date (date): Start date for news search
        end_date (date): End date for news search
        
    Returns:
        list: List of dictionaries containing article information
    """
    results = []
    
    # Handle the case of searching by stocks only
    if stocks and not keywords:
        for stock in stocks:
            # Kontan uses a different search URL structure
            search_url = f"https://investasi.kontan.co.id/search/{stock}"
            results.extend(search_kontan_page(search_url, stock, "", start_date, end_date))
    
    # Handle the case of searching by keywords only
    elif keywords and not stocks:
        for keyword in keywords:
            search_url = f"https://investasi.kontan.co.id/search/{keyword}"
            results.extend(search_kontan_page(search_url, "", keyword, start_date, end_date))
    
    # Handle the case of searching by both stocks and keywords
    else:
        # Build search URLs for each stock and keyword combination
        for stock in stocks:
            for keyword in keywords:
                # Construct search query
                query = f"{stock}+{keyword}"
                encoded_query = urllib.parse.quote(query)
                search_url = f"https://investasi.kontan.co.id/search/{encoded_query}"
                results.extend(search_kontan_page(search_url, stock, keyword, start_date, end_date))
    
    # Remove duplicates (same URL)
    unique_results = []
    seen_urls = set()
    for article in results:
        if article['url'] not in seen_urls:
            seen_urls.add(article['url'])
            unique_results.append(article)
    
    return unique_results

def search_kontan_page(search_url, stock, keyword, start_date, end_date):
    """
    Search a specific Kontan.co.id page for articles
    
    Args:
        search_url (str): URL to search
        stock (str): Stock symbol (may be empty)
        keyword (str): Keyword (may be empty)
        start_date (date): Start date for news search
        end_date (date): End date for news search
        
    Returns:
        list: List of dictionaries containing article information
    """
    results = []
    
    try:
        # Send request with proper headers to avoid being blocked
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept-Language': 'en-US,en;q=0.9',
        }
        response = requests.get(search_url, headers=headers)
        response.raise_for_status()
        
        # Parse the HTML content
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Find article elements - Kontan typically uses these classes
        articles = soup.select('.list-news__item') or soup.select('.article-list') or soup.select('.latest__item')
        
        # Process each article
        for article in articles:
            try:
                # Extract article link
                link_elem = article.find('a')
                if not link_elem or not hasattr(link_elem, 'attrs'):
                    continue
                
                url = link_elem.attrs.get('href', '')
                if not url:
                    continue
                
                # Handle relative URLs
                if url.startswith('/'):
                    url = 'https://kontan.co.id' + url
                
                # Extract article title
                title_elem = article.find('h2') or article.find('h3') or article.select_one('.latest__title')
                if not title_elem:
                    continue
                
                title = title_elem.text.strip()
                
                # Extract date
                date_elem = article.select_one('.date') or article.select_one('.article__date') or article.select_one('.latest__date')
                
                date = None
                if date_elem:
                    date_text = date_elem.text.strip()
                    try:
                        date = parse_indonesian_date(date_text)
                    except:
                        # If parsing fails, we'll try to extract it from the content later
                        pass
                
                # Fetch article content and try to extract date if not found
                article_content, article_pub_date = fetch_article_content(url, headers, source="kontan")
                
                # Use the publication date from article page if we found one
                if article_pub_date:
                    date = article_pub_date
                
                # If we still don't have a date, use current date
                if not date:
                    date = datetime.now().strftime('%Y-%m-%d')
                
                # Convert date string to date object for comparison
                article_date = datetime.strptime(date, '%Y-%m-%d').date()
                
                # Check if article date is within range
                if start_date <= article_date <= end_date:
                    # Add to results
                    results.append({
                        'stock': stock,
                        'keyword': keyword,
                        'title': title,
                        'date': date,
                        'url': url,
                        'source': 'Kontan.co.id',
                        'content': article_content
                    })
            except Exception as e:
                print(f"Error processing Kontan article: {e}")
        
        # Add delay to avoid rate limiting
        time.sleep(random.uniform(1.0, 3.0))
        
    except Exception as e:
        search_info = f"{stock}"
        if keyword:
            search_info += f" + {keyword}"
        print(f"Error scraping Kontan {search_info}: {e}")
    
    return results

def scrape_idx(stocks, keywords, start_date, end_date):
    """
    Scrape news from IDNFinancials related to IDX stocks
    
    Args:
        stocks (list): List of stock symbols to search for
        keywords (list): List of keywords to search for
        start_date (date): Start date for news search
        end_date (date): End date for news search
        
    Returns:
        list: List of dictionaries containing article information
    """
    results = []
    
    # Using IDNFinancials as the source for IDX stock news
    base_url = "https://www.idnfinancials.com/news"
    
    try:
        # Fetch latest IDX news from the stocks section
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept-Language': 'en-US,en;q=0.9,id;q=0.8',
        }
        
        response = requests.get(base_url, headers=headers)
        if response.status_code != 200:
            print(f"Failed to fetch IDNFinancials, status code: {response.status_code}")
            return results
            
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Find all news items
        news_items = soup.select('.row .card')
        
        if not news_items:
            # Try alternative selectors
            news_items = soup.select('article') or soup.select('.news-item') or soup.select('.post')
            
        if not news_items:
            print(f"No news items found on IDNFinancials")
            return results
        
        for item in news_items:
            try:
                # Extract link
                link_elem = item.find('a')
                if not link_elem:
                    continue
                
                url = None
                if 'href' in link_elem.attrs:
                    url = link_elem.attrs['href']
                else:
                    continue
                
                # Handle relative URLs
                if isinstance(url, str) and url.startswith('/'):
                    url = 'https://www.idnfinancials.com' + url
                
                # Extract title
                title_elem = item.select_one('h3') or item.select_one('h4') or item.select_one('.title')
                if not title_elem:
                    continue
                
                title = title_elem.text.strip()
                
                # Extract date
                date_elem = item.select_one('.date') or item.select_one('.post-date') or item.select_one('time')
                
                date = None
                if date_elem:
                    date_text = date_elem.text.strip()
                    try:
                        date = parse_indonesian_date(date_text)
                    except:
                        # Try different date format
                        try:
                            date_obj = datetime.strptime(date_text, '%d %b %Y')
                            date = date_obj.strftime('%Y-%m-%d')
                        except:
                            date = None
                
                # Fetch article content
                article_content = ""
                try:
                    content_response = requests.get(url, headers=headers)
                    if content_response.status_code == 200:
                        # Try to use trafilatura for better content extraction
                        content = trafilatura.extract(content_response.text, include_comments=False)
                        if content:
                            article_content = content
                        else:
                            # Fallback to BeautifulSoup
                            content_soup = BeautifulSoup(content_response.text, 'html.parser')
                            article_body = content_soup.select_one('.news-content') or content_soup.select_one('article')
                            if article_body:
                                paragraphs = article_body.find_all('p')
                                article_content = '\n'.join([p.text.strip() for p in paragraphs])
                            
                        # Try to extract date if we couldn't find it earlier
                        if not date:
                            content_soup = BeautifulSoup(content_response.text, 'html.parser')
                            date_elem = content_soup.select_one('.post-date') or content_soup.select_one('.date')
                            if date_elem:
                                date_text = date_elem.text.strip()
                                try:
                                    date = parse_indonesian_date(date_text)
                                except:
                                    try:
                                        date_obj = datetime.strptime(date_text, '%d %b %Y')
                                        date = date_obj.strftime('%Y-%m-%d')
                                    except:
                                        date = None
                except Exception as e:
                    print(f"Error fetching article content: {e}")
                
                # If still no date, try to extract from URL
                if not date and isinstance(url, str):
                    # Look for date patterns in the URL (common in news sites)
                    date_match = re.search(r'(\d{4})/(\d{1,2})/(\d{1,2})', url)
                    if date_match:
                        year, month, day = date_match.groups()
                        date = f"{year}-{month.zfill(2)}-{day.zfill(2)}"
                    else:
                        # For URLs with date in other formats
                        date_match = re.search(r'(\d{4})(\d{2})(\d{2})', url)
                        if date_match:
                            year, month, day = date_match.groups()
                            date = f"{year}-{month}-{day}"
                
                # If still no date, use current date minus 1 day (to be realistic)
                if not date:
                    yesterday = datetime.now() - timedelta(days=1)
                    date = yesterday.strftime('%Y-%m-%d')
                
                # Check if date string matches YYYY-MM-DD format
                if not re.match(r'\d{4}-\d{2}-\d{2}', date):
                    yesterday = datetime.now() - timedelta(days=1)
                    date = yesterday.strftime('%Y-%m-%d')
                
                # Convert date string to date object for comparison
                article_date = datetime.strptime(date, '%Y-%m-%d').date()
                
                # Check if article date is within range
                if start_date <= article_date <= end_date:
                    # Check if article matches any stock or keyword
                    article_text = f"{title} {article_content}".lower()
                    
                    matches_stock = False
                    matched_stock = ""
                    if stocks:
                        for stock in stocks:
                            if stock.lower() in article_text:
                                matches_stock = True
                                matched_stock = stock
                                break
                    else:
                        matches_stock = True  # No stocks specified = match all
                    
                    matches_keyword = False
                    matched_keyword = ""
                    if keywords:
                        for keyword in keywords:
                            if keyword.lower() in article_text:
                                matches_keyword = True
                                matched_keyword = keyword
                                break
                    else:
                        matches_keyword = True  # No keywords specified = match all
                    
                    # Only include if matches required criteria
                    if matches_stock and matches_keyword:
                        results.append({
                            'stock': matched_stock,
                            'keyword': matched_keyword,
                            'title': title,
                            'date': date,
                            'url': url,
                            'source': 'IDN Financials',
                            'content': article_content
                        })
            except Exception as e:
                print(f"Error processing IDNFinancials article: {e}")
                
        # Add delay to avoid rate limiting
        time.sleep(random.uniform(1.0, 2.0))
        
    except Exception as e:
        print(f"Error scraping IDNFinancials: {e}")
    
    return results

def fetch_article_content(url, headers, source="cnbc"):
    """
    Fetch and extract the content of an article and possibly update the publication date
    
    Args:
        url (str): URL of the article
        headers (dict): Request headers
        source (str): Source website name (cnbc, kontan, idx)
        
    Returns:
        tuple: (article_content, publication_date or None)
    """
    try:
        publication_date = None
        
        # First try to extract date from URL based on the source
        if source == "cnbc" and 'cnbcindonesia.com' in url:
            # Format: https://www.cnbcindonesia.com/section/YYYYMMDDHHMMSS-other-stuff
            parts = url.split('/')
            if len(parts) > 4:
                date_part = parts[4]
                # Check if this part starts with 8 digits (YYYYMMDD)
                if len(date_part) >= 8 and date_part[:8].isdigit():
                    year = date_part[0:4]
                    month = date_part[4:6]
                    day = date_part[6:8]
                    publication_date = f"{year}-{month}-{day}"
                    print(f"Date extracted from URL: {publication_date} for {url}")
        
        elif source == "kontan" and 'kontan.co.id' in url:
            # Try to extract date from Kontan URL formats
            date_pattern = r'kontan\.co\.id/news/.*-(\d{2})-(\d{2})-(\d{4})'
            match = re.search(date_pattern, url)
            if match:
                day, month, year = match.groups()
                publication_date = f"{year}-{month}-{day}"
                print(f"Date extracted from Kontan URL: {publication_date} for {url}")
        
        # Try to use trafilatura for better content extraction
        try:
            downloaded = trafilatura.fetch_url(url)
            if downloaded:
                # Extract main content
                content = trafilatura.extract(downloaded, include_comments=False)
                if content:
                    # If we don't have a date yet, try to get it from metadata
                    if not publication_date:
                        metadata = trafilatura.extract_metadata(downloaded)
                        if metadata and hasattr(metadata, 'date') and metadata.date:
                            try:
                                pub_date = metadata.date
                                if hasattr(pub_date, 'strftime'):
                                    publication_date = pub_date.strftime('%Y-%m-%d')
                                    print(f"Date from trafilatura metadata: {publication_date} for {url}")
                            except:
                                pass
                    
                    return content, publication_date
        except Exception as trafilatura_error:
            print(f"Trafilatura extraction failed: {trafilatura_error}")
        
        # Fallback to BeautifulSoup if trafilatura fails
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # If we still don't have a date, try to extract from HTML
        if not publication_date:
            # Common date containers across different sites
            date_selectors = [
                '.detail__date', '.date', '.article__date', '.time', '.cnbc-date',
                'time', '[itemprop="datePublished"]', '.publish-date', '.content-date',
                '.meta-date', '.article-time', '.post-date', '.news-date',
                '.tanggal', '.waktu', '.tgl-artikel'
            ]
            
            for selector in date_selectors:
                date_elem = soup.select_one(selector)
                if date_elem:
                    date_text = date_elem.text.strip()
                    # Try to parse the date
                    try:
                        publication_date = parse_indonesian_date(date_text)
                        print(f"Date extracted from element: {publication_date} for {url}")
                        break
                    except:
                        pass
        
        # Remove unwanted elements
        for tag in soup(['script', 'style', 'iframe', 'noscript', 'header', 'footer', 'nav']):
            tag.extract()
        
        # Find article content based on source
        if source == "cnbc":
            article_body = (
                soup.select_one('.detail_text') or 
                soup.select_one('.article-content') or 
                soup.select_one('.article-body')
            )
        elif source == "kontan":
            article_body = (
                soup.select_one('.read__content') or
                soup.select_one('.detail-artikel') or
                soup.select_one('.article-body')
            )
        elif source == "idx":
            article_body = (
                soup.select_one('.news-content') or
                soup.select_one('.article-content') or
                soup.select_one('.content-body')
            )
        else:
            # Generic content extraction for any source
            article_body = (
                soup.select_one('article') or
                soup.select_one('.article') or
                soup.select_one('.post-content') or
                soup.select_one('.entry-content') or
                soup.select_one('main')
            )
        
        if article_body:
            # Get paragraphs
            paragraphs = article_body.find_all('p')
            content = '\n'.join([p.text.strip() for p in paragraphs])
            
            # Remove extra whitespace
            content = re.sub(r'\s+', ' ', content).strip()
            return content, publication_date
        else:
            # If can't find article body, get all text
            text = soup.get_text(separator='\n')
            # Clean up text
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            return '\n'.join(lines), publication_date
    
    except Exception as e:
        print(f"Error fetching article content: {e}")
        return "Could not fetch article content.", None

def parse_indonesian_date(date_text):
    """
    Parse Indonesian date format to YYYY-MM-DD
    
    Args:
        date_text (str): Date text in Indonesian format
        
    Returns:
        str: Date in YYYY-MM-DD format
    """
    # Common Indonesian month names
    month_map = {
        'januari': '01', 'jan': '01',
        'februari': '02', 'feb': '02',
        'maret': '03', 'mar': '03',
        'april': '04', 'apr': '04',
        'mei': '05', 'may': '05',
        'juni': '06', 'jun': '06',
        'juli': '07', 'jul': '07',
        'agustus': '08', 'aug': '08',
        'september': '09', 'sep': '09',
        'oktober': '10', 'oct': '10',
        'november': '11', 'nov': '11',
        'desember': '12', 'dec': '12'
    }
    
    # Handle empty or None input
    if not date_text:
        return datetime.now().strftime('%Y-%m-%d')
    
    # Normalize date text
    date_text = date_text.lower().strip()
    
    # Filter out non-date information, sometimes time is included
    date_text = re.sub(r'\d{1,2}:\d{2}(:\d{2})?', '', date_text)
    date_text = re.sub(r'(pagi|siang|sore|malam|wib|wit|wita)', '', date_text)
    date_text = date_text.strip()
    
    # Try to extract date components
    try:
        # Check for common timestamp format
        if re.match(r'\d{10,}', date_text):
            # Unix timestamp
            try:
                ts = int(date_text[:10])
                return datetime.fromtimestamp(ts).strftime('%Y-%m-%d')
            except:
                pass
        
        # Pattern: DD Month YYYY or DD/MM/YYYY
        if any(month in date_text for month in month_map.keys()):
            # Format: DD Month YYYY
            for month_name, month_num in month_map.items():
                if month_name in date_text:
                    # Extract day and year, handling various formats
                    parts = re.sub(month_name, '', date_text).split()
                    day_parts = [p.strip('.,') for p in parts if p.strip('.,').isdigit() and len(p.strip('.,')) <= 2]
                    day = day_parts[0].zfill(2) if day_parts else '01'
                    
                    year_parts = [p.strip('.,') for p in parts if p.strip('.,').isdigit() and len(p.strip('.,')) >= 4]
                    year = year_parts[0] if year_parts else str(datetime.now().year)
                    
                    # Handle short year formats (convert '23' to '2023')
                    if len(year) == 2:
                        year = '20' + year
                    
                    # Validate day
                    day_num = int(day)
                    if day_num < 1:
                        day = '01'
                    elif day_num > 31:
                        day = '31'
                    
                    return f"{year}-{month_num}-{day}"
        
        # Handle common numeric formats
        if '/' in date_text:
            # Format: DD/MM/YYYY or MM/DD/YYYY
            parts = date_text.split('/')
            if len(parts) >= 3:
                if len(parts[2]) >= 4:  # YYYY is in 3rd position
                    day = parts[0].zfill(2)
                    month = parts[1].zfill(2)
                    year = parts[2][:4]
                    return f"{year}-{month}-{day}"
                elif len(parts[0]) == 4:  # YYYY is in 1st position
                    year = parts[0]
                    month = parts[1].zfill(2)
                    day = parts[2].zfill(2)
                    return f"{year}-{month}-{day}"
        
        elif '-' in date_text:
            # Format: YYYY-MM-DD or DD-MM-YYYY
            parts = date_text.split('-')
            if len(parts) >= 3:
                # Check if year is first or last
                if len(parts[0]) == 4:  # YYYY-MM-DD
                    return f"{parts[0]}-{parts[1].zfill(2)}-{parts[2].zfill(2)}"
                elif len(parts[2]) == 4:  # DD-MM-YYYY
                    day = parts[0].zfill(2)
                    month = parts[1].zfill(2)
                    year = parts[2][:4]
                    return f"{year}-{month}-{day}"
        
        # Parse date with year, month, day pattern
        date_pattern = r'(\d{4})[-/](\d{1,2})[-/](\d{1,2})'
        match = re.search(date_pattern, date_text)
        if match:
            year, month, day = match.groups()
            return f"{year}-{int(month):02d}-{int(day):02d}"
        
        # Parse date with day, month, year pattern
        date_pattern = r'(\d{1,2})[-/](\d{1,2})[-/](\d{4})'
        match = re.search(date_pattern, date_text)
        if match:
            day, month, year = match.groups()
            return f"{year}-{int(month):02d}-{int(day):02d}"
    
    except Exception as e:
        print(f"Date parsing error for '{date_text}': {e}")
    
    # Default to current date if parsing fails
    return datetime.now().strftime('%Y-%m-%d')
