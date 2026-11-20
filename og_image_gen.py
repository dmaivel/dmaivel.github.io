#!/usr/bin/env python3

import os
import re
import subprocess
from html import escape
from pathlib import Path
from datetime import datetime

def parse_frontmatter(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    match = re.match(r'^---\s*\n(.*?)\n---', content, re.DOTALL)
    if not match:
        return {}
    
    frontmatter = match.group(1)
    metadata = {}

    title_match = re.search(r'^title:\s*["\']?(.*?)["\']?\s*$', frontmatter, re.MULTILINE)
    if title_match:
        metadata['title'] = title_match.group(1).strip('"\'')

    subtitle_match = re.search(r'^subtitle:\s*["\']?(.*?)["\']?\s*$', frontmatter, re.MULTILINE)
    if subtitle_match:
        metadata['subtitle'] = subtitle_match.group(1).strip('"\'')

    date_match = re.search(r'^date:\s*["\']?(.*?)["\']?\s*$', frontmatter, re.MULTILINE)
    if date_match:
        metadata['date'] = date_match.group(1).strip('"\'')

    tags_match = re.search(r'^tags:\s*\[(.*?)\]', frontmatter, re.MULTILINE)
    if tags_match:
        tags_str = tags_match.group(1)
        tags = [tag.strip().strip('"\'') for tag in tags_str.split(',')]
        metadata['tags'] = [tag for tag in tags if tag]
    
    return metadata

def format_date(date_str):
    if not date_str:
        return ""
    
    try:
        dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        # as the post header shows it: "May 05, 2024"
        return dt.strftime("%b %d, %Y")
    except:
        return date_str

def generate_tags_html(tags):
    """The tags pair of the meta row, labelled like the post header."""
    if not tags:
        return ""

    label = 'tag' if len(tags) == 1 else 'tags'
    values = ' '.join(f'#{escape(tag)}' for tag in tags)
    return f'<div>\n        <dt>{label}</dt>\n        <dd>{values}</dd>\n      </div>'

def title_font_size(title):
    """Shrink the title as it grows so it stays within two lines."""
    n = len(title)
    if n <= 26:
        return 88
    if n <= 40:
        return 76
    if n <= 58:
        return 64
    return 54

def extract_stats_from_built_page(md_file_path):
    """Word count and read time as the post page shows them (hugo's
    .WordCount and .ReadingTime), so the card never disagrees with the page.
    Returns (words, minutes); either is None if the page lacks it."""
    md_path = Path(md_file_path)
    filename_stem = md_path.stem
    built_html = Path('public') / filename_stem / 'index.html'

    if not built_html.exists():
        print(f"  Warning: Built page not found at {built_html}")
        return None, None

    try:
        with open(built_html, 'r', encoding='utf-8') as f:
            content = f.read()

        # the post header's length: "M min \u00b7 N words" (N may be "4,576")
        match = re.search(r'(\d+) min \u00b7 ([\d,]+) words', content)
        if match:
            return match.group(2), match.group(1)

    except Exception as e:
        print(f"  Error reading built page: {e}")

    return None, None

def generate_og_image(md_file, template_path, output_dir):
    print(f"Processing: {md_file}")
    
    metadata = parse_frontmatter(md_file)
    
    if 'title' not in metadata:
        print(f"  Skipping: No title found")
        return
    
    title = metadata['title']
    print(f"  Creating thumbnail for: {title}")
    
    with open(template_path, 'r', encoding='utf-8') as f:
        html = f.read()
    
    formatted_date = format_date(metadata.get('date', ''))
    tags_html = generate_tags_html(metadata.get('tags', []))
    subtitle = metadata.get('subtitle')
    deck_html = f'<p class="deck">{escape(subtitle)}</p>' if subtitle else ''

    word_count, read_time = extract_stats_from_built_page(md_file)
    
    html = html.replace('{title}', escape(title))
    html = html.replace('{deck}', deck_html)
    html = html.replace('{title_size}', str(title_font_size(title)))
    html = html.replace('{date}', formatted_date)
    html = html.replace('{tags}', tags_html)
    html = html.replace('{read_time}', read_time or '0')
    html = html.replace('{word_count}', word_count or '0')

    temp_html = 'temp_og_image.html'
    with open(temp_html, 'w', encoding='utf-8') as f:
        f.write(html)

    try:
        subprocess.run([
            'google-chrome-stable',
            '--headless',
            '--screenshot',
            '--window-size=1200,630',
            '--virtual-time-budget=5000',
            temp_html
        ], check=True)
        
        image_name = Path(md_file).stem
        output_file = os.path.join(output_dir, f"{image_name}.png")
        
        if os.path.exists('screenshot.png'):
            os.makedirs(output_dir, exist_ok=True)
            os.rename('screenshot.png', output_file)
            print(f"  Created: {image_name}.png")
        
    except subprocess.CalledProcessError as e:
        print(f"  Error generating screenshot: {e}")
    finally:
        if os.path.exists(temp_html):
            os.remove(temp_html)

def main():
    content_dir = 'content/posts'
    template_path = 'og_image_template.html'
    output_dir = 'static/images'

    os.makedirs(output_dir, exist_ok=True)

    md_files = Path(content_dir).rglob('*.md')
    
    for md_file in md_files:
        if md_file.name == '_index.md':
            continue
        
        generate_og_image(md_file, template_path, output_dir)

if __name__ == '__main__':
    main()
