from flask import Flask, request, jsonify, redirect as flask_redirect
from flask_cors import CORS
from db_manager import DatabaseManager, Url
import string
from sqlalchemy import text
import os
import re
from urllib.parse import urlparse

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend communication

# Initialize database
db = DatabaseManager()
db.create_all()

# URL validation and formatting
def validate_and_format_url(url):
    """Validate and format URL, adding http:// if needed"""
    if not url:
        return None
    
    url = url.strip()
    
    # Add http:// if no protocol is specified
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    
    # Basic URL validation
    try:
        parsed = urlparse(url)
        if not parsed.netloc:
            return None
        
        # Additional validation for common patterns
        domain_pattern = r'^[a-zA-Z0-9]([a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?(\.[a-zA-Z0-9]([a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)*$'
        if not re.match(domain_pattern, parsed.netloc.split(':')[0]):
            return None
            
        return url
    except Exception:
        return None

# Base62 encoding function
def toBase62(id):
    chars = string.digits + string.ascii_letters
    base = len(chars)
    if id < base:
        return chars[id]
    else:
        return toBase62(id // base) + chars[id % base]

@app.route('/shorten', methods=['POST'])
def shorten_url():
    """Endpoint to shorten a URL"""
    try:
        data = request.get_json()
        url = data.get('url')
        
        if not url:
            return jsonify({'error': 'URL is required'}), 400
        
        # Validate and format URL
        formatted_url = validate_and_format_url(url)
        if not formatted_url:
            return jsonify({'error': 'Please enter a valid URL (e.g., google.com or https://google.com)'}), 400
            

        existing_url = db.find_by_original_url(original_url=formatted_url)
        if existing_url:
            return jsonify({
                'success': True,
                'short_url': f"{request.host_url}{existing_url['short_code']}",
                'short_code': existing_url['short_code'],
                'original_url': existing_url['original_url']
            })

        # Shorten URL
        with db.session_scope() as session:
            u = Url(original_url=formatted_url)
            session.add(u)
            session.flush()
            id = u.id
            if id:
                short_code = toBase62(id)
                u.short_code = short_code
                session.commit()
                short_url = f"{request.host_url}{short_code}"
                return jsonify({
                    'success': True,
                    'short_url': short_url,
                    'short_code': short_code,
                    'original_url': formatted_url
                })
                
        return jsonify({'error': 'Failed to create short URL'}), 500
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/<short_code>')
def redirect_short_url(short_code):
    """Redirect to original URL"""
    try:
        # Avoid conflicts with reserved paths
        if short_code in ['api', 'static', 'admin', 'favicon.ico']:
            return jsonify({'error': 'Invalid short code'}), 404
            
        sql = text("SELECT original_url, clicks FROM urls WHERE short_code = :short_code")
        rows = db.execute_raw(sql, {"short_code": short_code})
        if rows:
            original_url, current_clicks = rows[0]
            # Increment click count
            new_clicks = (current_clicks or 0) + 1
            db.update(Url, {"short_code": short_code}, {"clicks": new_clicks})
            # Perform actual redirect
            return flask_redirect(original_url)
        else:
            return jsonify({'error': 'Short URL not found'}), 404
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/preview/<short_code>')
def preview_short_url(short_code):
    """API endpoint to get redirect URL without redirecting (for preview)"""
    try:
        sql = text("SELECT original_url FROM urls WHERE short_code = :short_code")
        rows = db.execute_raw(sql, {"short_code": short_code})
        if rows:
            return jsonify({
                'success': True,
                'redirect_url': rows[0][0]
            })
        else:
            return jsonify({'error': 'Short URL not found'}), 404
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/stats/<short_code>')
def get_stats(short_code):
    """API endpoint to get URL statistics"""
    try:
        # Use the new safe method to get a dictionary
        url_data = db.get_url_as_dict(short_code=short_code)
        
        if url_data:
            # 'url_data' is now a simple dictionary, not a SQLAlchemy object
            created_at = url_data.get('created_at')
            created_at_iso = created_at.isoformat() if created_at else None

            return jsonify({
                'success': True,
                'short_code': url_data.get('short_code'),
                'original_url': url_data.get('original_url'),
                'clicks': url_data.get('clicks'),
                'created_at': created_at_iso
            })
        else:
            return jsonify({'error': 'Short URL not found'}), 404
            
    except Exception as e:
        print(f"Error in /stats/{short_code}: {e}")
        return jsonify({'error': 'An internal error occurred'}), 500

@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'message': 'URL Shortener API is running'})

if __name__ == '__main__':
    # Use host='0.0.0.0' to make the server accessible from any network interface.
    # Note: Running in debug mode is not recommended for a production environment.
    # Use a production-ready WSGI server like Gunicorn or Waitress for deployment.
    app.run(host='0.0.0.0', port=5000, debug=True)