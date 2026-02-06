"""
HBRC Rainfall Data Proxy Server
================================
A simple local proxy that fetches data from HBRC and serves it with proper CORS headers.
This eliminates the need for unreliable third-party CORS proxies.

Usage: python hbrc_proxy.py
Then open HBRC_RainGauge_Local.html in your browser.
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs, unquote
import urllib.request
import urllib.error
import ssl
import json
import sys
import threading
import time

# Configuration
PORT = 8765
HBRC_BASE_URL = "https://data.hbrc.govt.nz/Envirodata/EMAR.hts"

# Create an SSL context that doesn't verify certificates (for simplicity)
ssl_context = ssl.create_default_context()
ssl_context.check_hostname = False
ssl_context.verify_mode = ssl.CERT_NONE


class CORSProxyHandler(BaseHTTPRequestHandler):
    """HTTP handler that proxies requests to HBRC with CORS support."""
    
    def log_message(self, format, *args):
        """Custom log format with timestamp."""
        print(f"[{time.strftime('%H:%M:%S')}] {args[0]}")
    
    def send_cors_headers(self):
        """Add CORS headers to allow browser requests."""
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('Cache-Control', 'public, max-age=300')  # Cache for 5 min
    
    def do_OPTIONS(self):
        """Handle CORS preflight requests."""
        self.send_response(200)
        self.send_cors_headers()
        self.end_headers()
    
    def do_GET(self):
        """Handle GET requests."""
        parsed_path = urlparse(self.path)
        
        # Health check endpoint
        if parsed_path.path == '/health':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_cors_headers()
            self.end_headers()
            self.wfile.write(json.dumps({'status': 'ok', 'service': 'HBRC Proxy'}).encode())
            return
        
        # Main proxy endpoint: /proxy?url=...
        if parsed_path.path == '/proxy':
            query_params = parse_qs(parsed_path.query)
            
            if 'url' not in query_params:
                self.send_error(400, 'Missing "url" parameter')
                return
            
            target_url = unquote(query_params['url'][0])
            
            # Security: Only allow HBRC URLs
            if not target_url.startswith('https://data.hbrc.govt.nz/'):
                self.send_error(403, 'Only HBRC URLs are allowed')
                return
            
            self.proxy_request(target_url)
            return
        
        # Rainfall data endpoint: /rainfall?site=...&from=...&to=...
        if parsed_path.path == '/rainfall':
            query_params = parse_qs(parsed_path.query)
            
            site = query_params.get('site', [None])[0]
            from_date = query_params.get('from', [None])[0]
            to_date = query_params.get('to', [None])[0]
            
            if not all([site, from_date, to_date]):
                self.send_error(400, 'Missing required parameters: site, from, to')
                return
            
            # Build the HBRC URL
            target_url = (
                f"{HBRC_BASE_URL}?service=Hilltop&request=GetData"
                f"&Site={urllib.parse.quote(site)}"
                f"&Measurement=Rainfall"
                f"&From={urllib.parse.quote(from_date)}"
                f"&To={urllib.parse.quote(to_date)}"
            )
            
            self.proxy_request(target_url)
            return
        
        # Default: show usage info
        self.send_response(200)
        self.send_header('Content-Type', 'text/html')
        self.send_cors_headers()
        self.end_headers()
        
        usage_html = """
        <!DOCTYPE html>
        <html>
        <head><title>HBRC Proxy Server</title></head>
        <body style="font-family: system-ui; max-width: 600px; margin: 50px auto; padding: 20px;">
            <h1>🌧️ HBRC Proxy Server</h1>
            <p style="color: green; font-weight: bold;">✓ Server is running on port {port}</p>
            <h3>Endpoints:</h3>
            <ul>
                <li><code>/health</code> - Health check</li>
                <li><code>/rainfall?site=...&from=...&to=...</code> - Get rainfall data</li>
                <li><code>/proxy?url=...</code> - Generic proxy for HBRC URLs</li>
            </ul>
            <h3>Example:</h3>
            <code>/rainfall?site=Bridge%20Pa%20Climate&from=14/1/26&to=21/1/26</code>
            <p style="margin-top: 30px; color: #666;">
                Now open <strong>HBRC_RainGauge_Local.html</strong> in your browser!
            </p>
        </body>
        </html>
        """.format(port=PORT)
        
        self.wfile.write(usage_html.encode())
    
    def proxy_request(self, target_url):
        """Fetch data from HBRC and return it with CORS headers."""
        try:
            print(f"    -> Fetching: {target_url[:80]}...")
            
            # Create request with timeout
            req = urllib.request.Request(
                target_url,
                headers={
                    'User-Agent': 'HBRC-Rainfall-Explorer/1.0',
                    'Accept': 'application/xml, text/xml, */*'
                }
            )
            
            # Fetch with 30 second timeout
            with urllib.request.urlopen(req, timeout=30, context=ssl_context) as response:
                data = response.read()
                content_type = response.headers.get('Content-Type', 'text/xml')
                
                self.send_response(200)
                self.send_header('Content-Type', content_type)
                self.send_cors_headers()
                self.end_headers()
                self.wfile.write(data)
                
                print(f"    [OK] Success: {len(data)} bytes")
                
        except urllib.error.HTTPError as e:
            print(f"    [ERR] HTTP Error: {e.code}")
            self.send_error(e.code, f'HBRC returned error: {e.reason}')
            
        except urllib.error.URLError as e:
            print(f"    [ERR] URL Error: {e.reason}")
            self.send_error(502, f'Could not reach HBRC: {e.reason}')
            
        except Exception as e:
            print(f"    [ERR] Error: {str(e)}")
            self.send_error(500, f'Proxy error: {str(e)}')


def run_server():
    """Start the proxy server."""
    server_address = ('127.0.0.1', PORT)
    httpd = HTTPServer(server_address, CORSProxyHandler)
    
    print("=" * 50)
    print("  HBRC Rainfall Data Proxy Server")
    print("=" * 50)
    print(f"  [OK] Running on: http://localhost:{PORT}")
    print(f"  [OK] Health check: http://localhost:{PORT}/health")
    print("")
    print("  Open HBRC_RainGauge_Local.html in your browser!")
    print("  Press Ctrl+C to stop the server.")
    print("=" * 50)
    print("")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n\n  Server stopped.")
        httpd.shutdown()


if __name__ == '__main__':
    run_server()
