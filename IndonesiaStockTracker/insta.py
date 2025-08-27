import instaloader
import json
from datetime import datetime
import time
import os
import random

def create_instaloader_session():
    """Create an Instaloader session with better configuration"""
    L = instaloader.Instaloader(
        download_pictures=False,
        download_videos=False,
        download_video_thumbnails=False,
        download_geotags=False,
        download_comments=False,
        save_metadata=False,
        compress_json=False,
        max_connection_attempts=3,
        request_timeout=30
    )
    
    # Add random user agent to avoid detection
    user_agents = [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    ]
    
    L.context._session.headers.update({
        'User-Agent': random.choice(user_agents),
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Accept-Encoding': 'gzip, deflate',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
    })
    
    return L

def get_instagram_posts(username, max_posts=10):
    """Scrape posts from a specific Instagram account with improved error handling"""
    try:
        L = create_instaloader_session()
        
        print(f"Attempting to scrape posts from @{username}...")
        print("This may take a few minutes and could be blocked by Instagram...")
        
        # Try to get profile info first
        try:
            profile = instaloader.Profile.from_username(L.context, username)
            print(f"Profile found: {profile.full_name} ({profile.followers} followers)")
        except Exception as e:
            print(f"Error accessing profile @{username}: {e}")
            print("This account may be private or blocked")
            return []
        
        posts = []
        post_count = 0
        
        for post in profile.get_posts():
            if post_count >= max_posts:
                break
                
            try:
                post_data = {
                    'username': username,
                    'post_id': post.shortcode,
                    'caption': post.caption if post.caption else '',
                    'likes': post.likes,
                    'comments': post.comments,
                    'date_posted': post.date_local.strftime('%Y-%m-%d %H:%M:%S'),
                    'url': f"https://www.instagram.com/p/{post.shortcode}/",
                    'is_video': post.is_video,
                    'location': post.location.name if post.location else None,
                    'hashtags': [tag for tag in post.caption.split() if tag.startswith('#')] if post.caption else []
                }
                posts.append(post_data)
                post_count += 1
                print(f"  ✓ Scraped post {post_count}/{max_posts}")
                
                # Random delay to avoid detection
                delay = random.uniform(2, 5)
                time.sleep(delay)
                
            except Exception as e:
                print(f"  ✗ Error processing post: {e}")
                continue
                
        return posts
        
    except instaloader.exceptions.ConnectionException as e:
        print(f"Connection error for @{username}: {e}")
        print("Instagram may be blocking the connection. Try again later.")
        return []
    except instaloader.exceptions.BadCredentialsException as e:
        print(f"Authentication error for @{username}: {e}")
        print("Instagram may require login. Try using a session file.")
        return []
    except Exception as e:
        print(f"Unexpected error scraping @{username}: {e}")
        return []

def get_instagram_posts_by_hashtag(hashtag, max_posts=10):
    """Scrape posts from a specific hashtag with improved error handling"""
    try:
        L = create_instaloader_session()
        
        print(f"Attempting to scrape posts from #{hashtag}...")
        print("This may take a few minutes and could be blocked by Instagram...")
        
        # Try to get hashtag info first
        try:
            tag = instaloader.Hashtag.from_name(L.context, hashtag)
            print(f"Hashtag found: #{hashtag} ({tag.mediacount} posts)")
        except Exception as e:
            print(f"Error accessing hashtag #{hashtag}: {e}")
            print("This hashtag may be blocked or restricted")
            return []
        
        posts = []
        post_count = 0
        
        for post in tag.get_top_posts():
            if post_count >= max_posts:
                break
                
            try:
                post_data = {
                    'hashtag': hashtag,
                    'username': post.owner_username,
                    'post_id': post.shortcode,
                    'caption': post.caption if post.caption else '',
                    'likes': post.likes,
                    'comments': post.comments,
                    'date_posted': post.date_local.strftime('%Y-%m-%d %H:%M:%S'),
                    'url': f"https://www.instagram.com/p/{post.shortcode}/",
                    'is_video': post.is_video,
                    'location': post.location.name if post.location else None,
                    'hashtags': [tag for tag in post.caption.split() if tag.startswith('#')] if post.caption else []
                }
                posts.append(post_data)
                post_count += 1
                print(f"  ✓ Scraped post {post_count}/{max_posts}")
                
                # Random delay to avoid detection
                delay = random.uniform(2, 5)
                time.sleep(delay)
                
            except Exception as e:
                print(f"  ✗ Error processing post: {e}")
                continue
                
        return posts
        
    except Exception as e:
        print(f"Error scraping #{hashtag}: {e}")
        return []

def save_to_json(data, filename):
    """Save scraped data to JSON file"""
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"✓ Data saved to {filename}")
        print(f"  Total posts: {len(data)}")
    except Exception as e:
        print(f"Error saving data: {e}")

def show_troubleshooting_tips():
    """Show tips for successful Instagram scraping"""
    print("\n" + "="*60)
    print("TROUBLESHOOTING TIPS FOR INSTAGRAM SCRAPING")
    print("="*60)
    print("1. Instagram actively blocks scrapers - this is normal")
    print("2. Try again in 15-30 minutes if blocked")
    print("3. Use smaller post limits (5-10 posts)")
    print("4. Avoid scraping too frequently")
    print("5. Some accounts/hashtags may be completely blocked")
    print("6. Consider using Instagram's official API instead")
    print("7. Private accounts cannot be scraped")
    print("="*60)

def main():
    print("Instagram Scraper for IDX Stock Research")
    print("=" * 50)
    print("⚠️  WARNING: Instagram actively blocks scrapers!")
    print("   This tool may not work reliably due to anti-scraping measures.")
    print("=" * 50)
    
    while True:
        print("\nChoose scraping option:")
        print("1. Scrape Instagram account")
        print("2. Scrape hashtag posts")
        print("3. Scrape both account and hashtag")
        print("4. Show troubleshooting tips")
        print("5. Exit")
        
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == '1':
            username = input("Enter Instagram username (without @): ").strip()
            max_posts = int(input("Maximum posts to scrape (recommend 5-10): ") or "5")
            
            if username:
                posts = get_instagram_posts(username, max_posts)
                if posts:
                    filename = f"instagram_{username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                    save_to_json(posts, filename)
                else:
                    print("No posts found or error occurred.")
                    show_troubleshooting_tips()
                    
        elif choice == '2':
            hashtag = input("Enter hashtag (without #): ").strip()
            max_posts = int(input("Maximum posts to scrape (recommend 5-10): ") or "5")
            
            if hashtag:
                posts = get_instagram_posts_by_hashtag(hashtag, max_posts)
                if posts:
                    filename = f"instagram_hashtag_{hashtag}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                    save_to_json(posts, filename)
                else:
                    print("No posts found or error occurred.")
                    show_troubleshooting_tips()
                    
        elif choice == '3':
            username = input("Enter Instagram username (without @): ").strip()
            hashtag = input("Enter hashtag (without #): ").strip()
            max_posts = int(input("Maximum posts per source (recommend 5-10): ") or "5")
            
            all_posts = []
            
            if username:
                print(f"\nScraping account @{username}...")
                account_posts = get_instagram_posts(username, max_posts)
                all_posts.extend(account_posts)
                
            if hashtag:
                print(f"\nScraping hashtag #{hashtag}...")
                hashtag_posts = get_instagram_posts_by_hashtag(hashtag, max_posts)
                all_posts.extend(hashtag_posts)
                
            if all_posts:
                filename = f"instagram_combined_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                save_to_json(all_posts, filename)
            else:
                print("No posts found or error occurred.")
                show_troubleshooting_tips()
                
        elif choice == '4':
            show_troubleshooting_tips()
            
        elif choice == '5':
            print("Goodbye!")
            break
            
        else:
            print("Invalid choice. Please enter 1-5.")

if __name__ == "__main__":
    main()










