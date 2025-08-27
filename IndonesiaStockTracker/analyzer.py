import re

def analyze_news(article):
    """
    Analyze news articles to extract highlights without using OpenAI API
    
    Args:
        article (dict): Dictionary containing article information
        
    Returns:
        dict: Updated article dictionary with highlights
    """
    # Extract article details
    stock = article['stock']
    keyword = article['keyword']
    title = article['title']
    content = article.get('content', '')
    
    # Extract paragraphs containing keywords
    highlights = extract_keyword_highlights(content, keyword, stock)
    
    # Return updated article with highlights
    result = article.copy()
    result['summary'] = highlights  # Keep the field name for compatibility
    
    # Remove the full content to save space
    if 'content' in result:
        del result['content']
        
    return result

def extract_keyword_highlights(content, keyword, stock):
    """
    Extract paragraphs containing the keywords
    
    Args:
        content (str): Article content
        keyword (str): Keyword to search for
        stock (str): Stock symbol to search for
    
    Returns:
        str: Highlighted paragraphs containing keywords
    """
    if not content or len(content) < 10:
        return f"Tidak ada konten yang mengandung kata kunci {keyword} atau saham {stock}."
    
    # Clean the content
    clean_content = re.sub(r'\s+', ' ', content).strip()
    
    # Split into paragraphs (we'll use periods followed by spaces as separators)
    paragraphs = re.split(r'(?<=[.!?])\s+', clean_content)
    
    # Search for paragraphs containing the keyword or stock (case-insensitive)
    keyword_lower = keyword.lower() if keyword else ""
    stock_lower = stock.lower() if stock else ""
    
    matching_paragraphs = []
    
    for paragraph in paragraphs:
        paragraph_lower = paragraph.lower()
        # Check if paragraph contains the keyword
        if keyword and keyword_lower in paragraph_lower:
            matching_paragraphs.append(paragraph)
        # Check if paragraph contains the stock symbol (with word boundary check)
        elif stock and (
            # Check for exact stock match or stock with space/punctuation before/after
            f" {stock_lower}" in paragraph_lower or 
            f"{stock_lower} " in paragraph_lower or
            f"{stock_lower}." in paragraph_lower or
            f"{stock_lower}," in paragraph_lower or
            f"({stock_lower}" in paragraph_lower or
            f"{stock_lower})" in paragraph_lower or
            paragraph_lower.startswith(stock_lower) or
            # Special check for ITMG and other stocks
            re.search(r'\b' + re.escape(stock_lower) + r'\b', paragraph_lower)
        ):
            matching_paragraphs.append(paragraph)
    
    # If no matching paragraphs, get the first 1-2 paragraphs
    if not matching_paragraphs and paragraphs:
        num_paragraphs = min(2, len(paragraphs))
        matching_paragraphs = paragraphs[:num_paragraphs]
        
    # Combine matching paragraphs with highlighting
    if matching_paragraphs:
        # Join the paragraphs and highlight keywords
        highlights = " ".join(matching_paragraphs)
        
        # Keep it reasonably short
        if len(highlights) > 500:
            highlights = highlights[:497] + "..."
            
        return highlights
    else:
        return f"Tidak ada paragraf yang secara spesifik menyebutkan {keyword} atau {stock}."

def generate_simple_significance(title, content, stock, keyword):
    """
    Generate a simple explanation of investment significance
    
    Args:
        title (str): Article title
        content (str): Article content
        stock (str): Stock symbol
        keyword (str): Keyword
    
    Returns:
        str: Simple explanation of investment significance
    """
    # Determine sentiment based on keyword and basic patterns
    sentiment = "netral"
    positive_words = ["naik", "meningkat", "positif", "untung", "laba", "profit", "sukses", "berhasil"]
    negative_words = ["turun", "menurun", "negatif", "rugi", "gagal", "jatuh", "melambat"]
    
    # Check title and content for sentiment indicators
    lower_title = title.lower()
    lower_content = content.lower() if content else ""
    combined_text = lower_title + " " + lower_content
    
    pos_count = sum(1 for word in positive_words if word in combined_text)
    neg_count = sum(1 for word in negative_words if word in combined_text)
    
    if pos_count > neg_count:
        sentiment = "positif"
    elif neg_count > pos_count:
        sentiment = "negatif"
    
    # Create a basic explanation
    if keyword.lower() == "dividen":
        explanation = f"Berita tentang dividen {stock} ini kemungkinan memiliki dampak {sentiment} bagi investor. "
        explanation += f"Informasi dividen biasanya mempengaruhi keputusan investor jangka panjang. "
        
        if sentiment == "positif":
            explanation += f"Investor yang memiliki saham {stock} bisa mendapatkan keuntungan dari pembagian dividen. "
            explanation += f"Strategi yang bisa dipertimbangkan adalah mempertahankan kepemilikan saham untuk menikmati dividen."
        elif sentiment == "negatif":
            explanation += f"Ada kemungkinan dividen yang dibagikan lebih rendah dari ekspektasi pasar. "
            explanation += f"Investor perlu mengkaji ulang ekspektasi pendapatan dividen dari saham {stock}."
        else:
            explanation += f"Investor perlu menganalisis lebih lanjut untuk menentukan dampak berita ini. "
            explanation += f"Penting untuk membandingkan dengan dividen sebelumnya dan rata-rata industri."
    
    elif keyword.lower() == "akuisisi":
        explanation = f"Berita akuisisi yang terkait dengan {stock} ini berpotensi memiliki dampak {sentiment} bagi investor. "
        explanation += f"Akuisisi dapat mengubah struktur bisnis dan prospek perusahaan secara signifikan. "
        
        if sentiment == "positif":
            explanation += f"Akuisisi ini mungkin memperkuat posisi {stock} di pasar atau membuka peluang bisnis baru. "
            explanation += f"Investor dapat mempertimbangkan untuk mempertahankan atau menambah posisi di saham ini."
        elif sentiment == "negatif":
            explanation += f"Ada kekhawatiran bahwa akuisisi ini mungkin terlalu mahal atau tidak sesuai dengan strategi perusahaan. "
            explanation += f"Investor perlu memantau perkembangan lebih lanjut dan dampaknya terhadap kinerja keuangan."
        else:
            explanation += f"Perlu analisis lebih mendalam tentang target akuisisi dan nilai transaksi. "
            explanation += f"Investor sebaiknya menunggu informasi lebih lanjut sebelum mengambil keputusan."
    
    else:
        explanation = f"Berita tentang {stock} terkait dengan {keyword} ini memiliki sentimen {sentiment}. "
        explanation += f"Berita ini dapat mempengaruhi persepsi pasar terhadap saham {stock}. "
        
        if sentiment == "positif":
            explanation += f"Investor bisa mempertimbangkan untuk mempertahankan atau menambah posisi di saham {stock}. "
            explanation += f"Penting untuk memantau apakah berita positif ini diikuti oleh kenaikan harga saham."
        elif sentiment == "negatif":
            explanation += f"Investor perlu berhati-hati dan memantau perkembangan lebih lanjut terkait berita ini. "
            explanation += f"Pertimbangkan untuk mengevaluasi ulang posisi investasi di saham {stock}."
        else:
            explanation += f"Investor sebaiknya mencari informasi tambahan sebelum mengambil keputusan investasi. "
            explanation += f"Penting untuk mempertimbangkan berita ini dalam konteks yang lebih luas."
            
    return explanation
