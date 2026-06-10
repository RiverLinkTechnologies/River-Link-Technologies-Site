import os
import subprocess
import requests

# Configurable paths and target API endpoints
LOG_FILE = os.environ.get("NGINX_ACCESS_LOG", "/var/log/nginx/access.log")
COLLECT_URL = os.environ.get("COLLECT_SERVER_URL", "http://127.0.0.1:5000/api/collect_server")

def parse_line(line):
    """
    Parses a single line from the Nginx access log file into standard fields.
    """
    try:
        parts = line.split(' "')
        if len(parts) >= 3:
            ip = parts[0].split(' ')[0]
            req = parts[1].split('"')[0].split(' ')
            method = req[0] if len(req) > 0 else '-'
            uri = req[1] if len(req) > 1 else '-'
            
            status_part = line.split('" ')[1].split(' ')
            status = status_part[0] if len(status_part) > 0 else '-'
            
            referrer = parts[2].split('"')[0] if len(parts) > 2 else '-'
            ua = parts[3].split('"')[0] if len(parts) > 3 else '-'
            
            return {
                'ip': ip,
                'method': method,
                'uri': uri,
                'status': status,
                'referrer': referrer,
                'ua': ua
            }
    except Exception:
        pass
    return None

def monitor():
    """
    Tails the Nginx log file in real-time, parsing visitor telemetry
    and forwarding it to the internal Flask server.
    """
    if not os.path.exists(LOG_FILE):
        print(f"Error: Nginx access log file not found at {LOG_FILE}")
        return

    # Run the system shell command 'tail -F' to follow log updates dynamically
    f = subprocess.Popen(['tail', '-F', LOG_FILE], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    print(f"Monitoring Nginx traffic on {LOG_FILE}...")

    while True:
        line = f.stdout.readline().decode('utf-8', errors='ignore')
        if line:
            data = parse_line(line)
            if data:
                # Bypass tracking requests for system static assets or telemetry collection API
                if '/api/' in data['uri'] or 'analytics' in data['uri'] or '.css' in data['uri'] or '.PNG' in data['uri']:
                    continue
                try:
                    # Securely forward the visitor logs locally to the analytics server
                    requests.post(COLLECT_URL, json=data, timeout=2)
                except Exception:
                    pass

if __name__ == '__main__':
    monitor()
