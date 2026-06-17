from flask import Flask, jsonify, render_template, request
import urllib.request
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup
import traceback

app = Flask(__name__)

# Parse feed function
def fetch_and_parse_feed():
    url = "https://docs.cloud.google.com/feeds/bigquery-release-notes.xml"
    req = urllib.request.Request(
        url, 
        headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
    )
    with urllib.request.urlopen(req) as response:
        xml_data = response.read()
    
    root = ET.fromstring(xml_data)
    namespaces = {'atom': 'http://www.w3.org/2005/Atom'}
    entries = root.findall('atom:entry', namespaces)
    
    all_updates = []
    
    for entry in entries:
        entry_title = entry.find('atom:title', namespaces).text # E.g. "June 15, 2026"
        entry_updated = entry.find('atom:updated', namespaces).text
        entry_id = entry.find('atom:id', namespaces).text
        content_node = entry.find('atom:content', namespaces)
        content_html = content_node.text if content_node is not None else ""
        
        if not content_html:
            continue
            
        soup = BeautifulSoup(content_html, 'html.parser')
        
        current_category = None
        current_content_parts = []
        
        def add_update(cat, parts):
            if cat.lower() in ('deprecated', 'deprecation'):
                return
            html_str = "".join(str(x) for x in parts).strip()
            # Clean empty elements or whitespace
            if not html_str:
                return
            temp_soup = BeautifulSoup(html_str, 'html.parser')
            text_str = temp_soup.get_text().strip()
            
            # Format clean tweet draft text
            # Ensure it fits Twitter limit (max 280) but draft it around 230 characters to allow for hashtags/links
            draft_body = text_str
            # Trim white spaces or multiple lines inside draft
            draft_body = " ".join(draft_body.split())
            
            # Formulate full draft text
            header = f"BigQuery {cat} ({entry_title}): "
            footer = " #BigQuery #GoogleCloud"
            max_body_len = 280 - len(header) - len(footer) - 5
            
            if len(draft_body) > max_body_len:
                draft_body = draft_body[:max_body_len] + "..."
                
            tweet_draft = f"{header}{draft_body}{footer}"
            
            all_updates.append({
                'id': f"{entry_id}#{cat}_{len(all_updates)}",
                'date': entry_title,
                'updated_raw': entry_updated,
                'category': cat,
                'html': html_str,
                'text': text_str,
                'tweet_draft': tweet_draft
            })
        
        # Iterate through children
        for child in soup.contents:
            if hasattr(child, 'name') and child.name == 'h3':
                if current_category:
                    add_update(current_category, current_content_parts)
                current_category = child.get_text().strip()
                current_content_parts = []
            elif child:
                # If we don't have a category yet, default to "Update" if there's text/html content
                if not current_category and str(child).strip():
                    current_category = "Update"
                current_content_parts.append(child)
        
        # Add the last block
        if current_category:
            add_update(current_category, current_content_parts)
            
    return all_updates

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/releases')
def get_releases():
    try:
        updates = fetch_and_parse_feed()
        return jsonify({
            'success': True,
            'updates': updates,
            'count': len(updates)
        })
    except Exception as e:
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    # Using port 5000 as requested
    app.run(debug=True, host='127.0.0.1', port=5000)
