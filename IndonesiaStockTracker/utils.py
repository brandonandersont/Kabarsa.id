import os
import pandas as pd

def save_to_csv(data, filename):
    """
    Save analysis results to a CSV file
    
    Args:
        data (list): List of dictionaries containing analysis results
        filename (str): Name of the CSV file to save
    """
    if not data:
        print("No data to save.")
        return
    
    # Convert list of dictionaries to DataFrame
    df = pd.DataFrame(data)
    
    # Ensure we have all required columns
    required_columns = ['stock', 'keyword', 'title', 'date', 'summary', 'explanation', 'source', 'url']
    for column in required_columns:
        if column not in df.columns:
            df[column] = ""
    
    # Reorder columns
    df = df[required_columns]
    
    # Replace empty values with "None"
    df = df.fillna("None")
    
    # Replace empty strings with "None"
    for col in df.columns:
        df[col] = df[col].apply(lambda x: "None" if x == "" else x)
    
    # Save to CSV
    df.to_csv(filename, index=False, encoding='utf-8-sig')
    print(f"Results saved to {filename}")

def load_from_csv(filename):
    """
    Load analysis results from a CSV file
    
    Args:
        filename (str): Name of the CSV file to load
        
    Returns:
        DataFrame: DataFrame containing analysis results
    """
    if not os.path.exists(filename):
        return pd.DataFrame()
    
    try:
        df = pd.read_csv(filename, encoding='utf-8-sig')
        return df
    except Exception as e:
        print(f"Error loading CSV: {e}")
        return pd.DataFrame()

def get_stocks_count(df):
    """
    Get count of articles by stock
    
    Args:
        df (DataFrame): DataFrame containing analysis results
        
    Returns:
        DataFrame: DataFrame with stock counts
    """
    if df.empty:
        return pd.DataFrame()
    
    stock_counts = df['stock'].value_counts().reset_index()
    stock_counts.columns = ['stock', 'count']
    return stock_counts

def get_keywords_count(df):
    """
    Get count of articles by keyword
    
    Args:
        df (DataFrame): DataFrame containing analysis results
        
    Returns:
        DataFrame: DataFrame with keyword counts
    """
    if df.empty:
        return pd.DataFrame()
    
    keyword_counts = df['keyword'].value_counts().reset_index()
    keyword_counts.columns = ['keyword', 'count']
    return keyword_counts
