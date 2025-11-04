#!/usr/bin/env python3
"""
Web scraper that extracts full HTML including inline and external CSS/JavaScript
"""

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import os
import argparse
import time


def fetch_external_resource(url, base_url, timeout=30, max_retries=3):
    """Fetch external CSS or JS file content with retry logic"""
    full_url = urljoin(base_url, url)
    
    for attempt in range(max_retries):
        try:
            response = requests.get(full_url, timeout=timeout)
            response.raise_for_status()
            return response.text
        except Exception as e:
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt  # Exponential backoff: 1s, 2s, 4s
                print(f"Warning: Failed to fetch {url} (attempt {attempt + 1}/{max_retries}), retrying in {wait_time}s...")
                time.sleep(wait_time)
            else:
                print(f"Warning: Could not fetch {url} after {max_retries} attempts: {e}")
                return f"/* Could not fetch: {url} */"


def scrape_full_html(url, inline_resources=True, timeout=60, max_retries=3):
    """
    Scrape a webpage and optionally inline all CSS and JavaScript
    
    Args:
        url: The URL to scrape
        inline_resources: If True, fetch and inline external CSS/JS files
        timeout: Request timeout in seconds (default: 60)
        max_retries: Maximum number of retry attempts (default: 3)
    
    Returns:
        Complete HTML string with all resources
    """
    # Fetch the main page with retries
    for attempt in range(max_retries):
        try:
            response = requests.get(url, timeout=timeout)
            response.raise_for_status()
            break
        except Exception as e:
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt  # Exponential backoff: 1s, 2s, 4s
                print(f"Failed to fetch page (attempt {attempt + 1}/{max_retries}), retrying in {wait_time}s...")
                time.sleep(wait_time)
            else:
                print(f"Error scraping {url} after {max_retries} attempts: {e}")
                return None
    
    try:
        soup = BeautifulSoup(response.text, 'html.parser')
        
        if inline_resources:
            # Inline external CSS files
            for link in soup.find_all('link', rel='stylesheet'):
                href = link.get('href')
                if href:
                    css_content = fetch_external_resource(href, url, timeout, max_retries)
                    # Replace link tag with style tag
                    style_tag = soup.new_tag('style')
                    style_tag.string = f"\n/* Inlined from: {href} */\n{css_content}\n"
                    link.replace_with(style_tag)
            
            # Inline external JavaScript files
            for script in soup.find_all('script', src=True):
                src = script.get('src')
                if src:
                    js_content = fetch_external_resource(src, url, timeout, max_retries)
                    # Replace script tag with inline script
                    new_script = soup.new_tag('script')
                    new_script.string = f"\n/* Inlined from: {src} */\n{js_content}\n"
                    script.replace_with(new_script)
        
        return str(soup)
    
    except Exception as e:
        print(f"Error scraping {url}: {e}")
        return None


def save_to_file(content, filename):
    """Save content to a file"""
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Saved to: {filename}")


def main():
    parser = argparse.ArgumentParser(
        description='Scrape full HTML including CSS and JavaScript'
    )
    parser.add_argument('url', help='URL to scrape')
    parser.add_argument(
        '-o', '--output',
        default='scraped.html',
        help='Output filename (default: scraped.html)'
    )
    parser.add_argument(
        '--no-inline',
        action='store_true',
        help='Do not inline external CSS/JS (keep as references)'
    )
    parser.add_argument(
        '-t', '--timeout',
        type=int,
        default=60,
        help='Request timeout in seconds (default: 60)'
    )
    parser.add_argument(
        '-r', '--retries',
        type=int,
        default=3,
        help='Maximum number of retry attempts (default: 3)'
    )
    
    args = parser.parse_args()
    
    print(f"Scraping: {args.url}")
    html_content = scrape_full_html(args.url, inline_resources=not args.no_inline, timeout=args.timeout, max_retries=args.retries)
    
    if html_content:
        save_to_file(html_content, args.output)
        print("✓ Scraping completed successfully")
    else:
        print("✗ Scraping failed")
        return 1
    
    return 0


if __name__ == '__main__':
    exit(main())
