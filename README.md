# HTML Scraper

A Python tool for scraping complete HTML pages including all CSS and JavaScript.

## Features

- Fetches complete HTML from any URL
- Inlines external CSS stylesheets
- Inlines external JavaScript files
- Preserves inline styles and scripts
- Option to keep external references

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Basic usage (inline all resources):
```bash
python scraper.py https://example.com
```

### Specify output file:
```bash
python scraper.py https://example.com -o output.html
```

### Keep external references (no inlining):
```bash
python scraper.py https://example.com --no-inline
```

## Examples

```bash
# Scrape a website and save to custom file
python scraper.py https://github.com -o github.html

# Scrape without inlining external resources
python scraper.py https://example.com --no-inline -o page.html
```

## How it works

1. Fetches the HTML from the target URL
2. Parses the HTML using BeautifulSoup
3. Finds all external CSS (`<link rel="stylesheet">`) and JavaScript (`<script src="">`) references
4. Fetches each external resource
5. Replaces external references with inline `<style>` and `<script>` tags
6. Saves the complete HTML to a file

## Requirements

- Python 3.7+
- requests
- beautifulsoup4
- lxml
