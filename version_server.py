"""
Flask backend server to fetch latest Chrome and Edge browser versions.
Bypasses CORS restrictions by fetching from server-side.
"""

from flask import Flask, jsonify
from flask_cors import CORS
import requests
import re
from bs4 import BeautifulSoup

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# URLs to fetch version information
CHROME_RELEASES_URL = "https://chromereleases.googleblog.com/search/label/Stable%20updates"
EDGE_RELEASES_URL = "https://learn.microsoft.com/en-us/deployedge/microsoft-edge-relnote-stable-channel"


def get_chrome_version():
    """
    Fetch the latest Chrome stable version from Chrome Releases blog.
    Returns version string like "144.0.6367.60" or None if not found.
    """
    try:
        response = requests.get(CHROME_RELEASES_URL, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Look for version pattern in the page content
        # Chrome versions follow pattern like "144.0.6367.60"
        version_pattern = r'\b(\d{2,3}\.\d+\.\d+\.\d+)\b'
        
        # Search in the main content area
        text_content = soup.get_text()
        matches = re.findall(version_pattern, text_content)
        
        if matches:
            # Return the first version found (usually the latest)
            return matches[0]
        
        return None
        
    except Exception as e:
        print(f"Error fetching Chrome version: {e}")
        return None


def get_edge_version():
    """
    Fetch the latest Edge stable version from Microsoft Edge release notes.
    Returns version string like "144.0.3719.82" or None if not found.
    """
    try:
        response = requests.get(EDGE_RELEASES_URL, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Look for version pattern in headers
        # Edge versions follow pattern like "Version 144.0.3719.82"
        version_pattern = r'Version (\d{2,3}\.\d+\.\d+\.\d+)'
        
        # Search in h2 tags first (version headers)
        for header in soup.find_all(['h2', 'h3']):
            match = re.search(version_pattern, header.get_text())
            if match:
                return match.group(1)
        
        # If not found in headers, search whole content
        text_content = soup.get_text()
        match = re.search(version_pattern, text_content)
        if match:
            return match.group(1)
        
        return None
        
    except Exception as e:
        print(f"Error fetching Edge version: {e}")
        return None


@app.route('/', methods=['GET'])
def index():
    """Root endpoint - shows API documentation."""
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Browser Version API Server</title>
        <style>
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                display: flex;
                justify-content: center;
                align-items: center;
                padding: 20px;
                margin: 0;
            }
            .container {
                background: white;
                border-radius: 15px;
                padding: 40px;
                max-width: 700px;
                box-shadow: 0 10px 40px rgba(0,0,0,0.3);
            }
            h1 { color: #667eea; margin-bottom: 20px; }
            h2 { color: #764ba2; margin-top: 30px; }
            .endpoint {
                background: #f8f9fa;
                padding: 15px;
                border-radius: 8px;
                margin: 15px 0;
                border-left: 4px solid #667eea;
            }
            .endpoint code {
                background: #e9ecef;
                padding: 3px 8px;
                border-radius: 4px;
                font-family: 'Courier New', monospace;
            }
            a {
                color: #667eea;
                text-decoration: none;
                font-weight: bold;
            }
            a:hover { text-decoration: underline; }
            .status {
                display: inline-block;
                background: #10b981;
                color: white;
                padding: 5px 15px;
                border-radius: 20px;
                font-size: 0.9em;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🌐 Browser Version API Server</h1>
            <p><span class="status">✅ Running</span></p>
            
            <h2>Available Endpoints:</h2>
            
            <div class="endpoint">
                <strong>📊 Get Latest Versions</strong><br>
                <code>GET /api/latest-versions</code><br>
                <a href="/api/latest-versions" target="_blank">Try it now →</a>
                <p>Returns the latest Chrome and Edge versions as JSON.</p>
            </div>
            
            <div class="endpoint">
                <strong>💚 Health Check</strong><br>
                <code>GET /health</code><br>
                <a href="/health" target="_blank">Try it now →</a>
                <p>Check if the server is running.</p>
            </div>
            
            <h2>Usage:</h2>
            <p>This server provides a REST API to fetch the latest browser versions from official sources. It bypasses CORS restrictions for the frontend application.</p>
            
            <p><strong>Frontend App:</strong> Open <code>chrome_version_demo.html</code> in your browser to see the full version comparison interface.</p>
        </div>
    </body>
    </html>
    """
    return html


@app.route('/api/latest-versions', methods=['GET'])
def get_latest_versions():
    """
    API endpoint to get latest Chrome and Edge versions.
    Returns JSON: {"chrome": "144.0.xxx.xx", "edge": "144.0.xxx.xx", "status": "success"}
    """
    chrome_version = get_chrome_version()
    edge_version = get_edge_version()
    
    response = {
        "chrome": chrome_version,
        "edge": edge_version,
        "status": "success" if (chrome_version or edge_version) else "partial_failure"
    }
    
    return jsonify(response)


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "running", "message": "Version server is operational"})


if __name__ == '__main__':
    print("=" * 60)
    print("Browser Version Detection Server")
    print("=" * 60)
    print("Server starting on http://localhost:5000")
    print("API Endpoint: http://localhost:5000/api/latest-versions")
    print("Health Check: http://localhost:5000/health")
    print("=" * 60)
    print("\nPress Ctrl+C to stop the server\n")
    
    app.run(debug=True, port=5000)
