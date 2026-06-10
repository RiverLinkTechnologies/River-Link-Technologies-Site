import os
import sqlite3
import datetime
import geoip2.database
import json
import secrets
import time
from flask import Flask, request, jsonify, make_response

app = Flask(__name__)

# Active admin session tokens (stored in-memory for security)
active_sessions = set()

# Configurable Paths & Variables (overridable via Environment Variables)
DB_PATH = os.environ.get("RIVERLINK_DB_PATH", "/root/analytics_v3.db")
CITY_DB = os.environ.get("RIVERLINK_CITY_DB", "/root/GeoLite2-City.mmdb")
ASN_DB = os.environ.get("RIVERLINK_ASN_DB", "/root/GeoLite2-ASN.mmdb")
OTP_FILE = os.environ.get("RIVERLINK_OTP_FILE", "/tmp/.riverlink_otp")

def init_db():
    """
    Initializes the SQLite database with the advanced schema for visitor tracking.
    """
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS visitors
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  timestamp TEXT,
                  ip TEXT,
                  city TEXT,
                  country TEXT,
                  lat REAL,
                  lon REAL,
                  asn TEXT,
                  isp TEXT,
                  user_agent TEXT,
                  fingerprint_hash TEXT,
                  referrer TEXT,
                  raw_fingerprint TEXT,
                  hit_type TEXT,
                  method TEXT,
                  uri TEXT,
                  status TEXT)''')
    conn.commit()
    conn.close()

init_db()

def get_geo(ip):
    """
    Resolves the geographical location and ISP (ASN Organization) of an IP address
    using local MaxMind GeoLite2 databases.
    """
    geo = {"city": "Unknown", "country": "Unknown", "lat": 0.0, "lon": 0.0, "asn": "Unknown", "isp": "Unknown"}
    try:
        with geoip2.database.Reader(CITY_DB) as reader:
            resp = reader.city(ip)
            geo["city"] = resp.city.name or "Unknown"
            geo["country"] = resp.country.name or "Unknown"
            geo["lat"] = resp.location.latitude or 0.0
            geo["lon"] = resp.location.longitude or 0.0
    except Exception:
        pass
        
    try:
        with geoip2.database.Reader(ASN_DB) as reader:
            resp = reader.asn(ip)
            geo["asn"] = f"AS{resp.autonomous_system_number}"
            geo["isp"] = resp.autonomous_system_organization or "Unknown"
    except Exception:
        pass
        
    return geo

@app.route('/api/collect', methods=['POST'])
def collect():
    """
    Public API endpoint to receive high-precision browser-fingerprinting telemetry
    from the client-side JavaScript.
    """
    data = request.json
    ip = request.headers.get('X-Forwarded-For', request.remote_addr)
    if ip and ',' in ip:
        ip = ip.split(',')[0].strip()
        
    geo = get_geo(ip)
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""INSERT INTO visitors 
                 (timestamp, ip, city, country, lat, lon, asn, isp, user_agent, fingerprint_hash, referrer, raw_fingerprint, hit_type, method, uri, status) 
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
              (datetime.datetime.now().isoformat(), 
               ip, geo["city"], geo["country"], geo["lat"], geo["lon"], geo["asn"], geo["isp"],
               request.headers.get('User-Agent', 'Unknown'), 
               str(data.get('fingerprint', 'Unknown')),
               request.headers.get('Referer', 'Direct'),
               json.dumps(data.get('raw_data', {})),
               'Deep JS Fingerprint', 'POST', 'Index / Landing Page', '200'))
    conn.commit()
    conn.close()
    return jsonify({"status": "ok"})

@app.route('/api/collect_server', methods=['POST'])
def collect_server():
    """
    Private endpoint accessible only by the local Nginx monitor process
    to log raw page hits and scan attempts in real-time.
    """
    if request.remote_addr != '127.0.0.1':
        return jsonify({"error": "Forbidden"}), 403
        
    data = request.json
    ip = data.get('ip', '0.0.0.0')
    geo = get_geo(ip)
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""INSERT INTO visitors 
                 (timestamp, ip, city, country, lat, lon, asn, isp, user_agent, fingerprint_hash, referrer, raw_fingerprint, hit_type, method, uri, status) 
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
              (datetime.datetime.now().isoformat(), 
               ip, geo["city"], geo["country"], geo["lat"], geo["lon"], geo["asn"], geo["isp"],
               data.get('ua', 'Unknown'), 
               'Server Scan/Hit',
               data.get('referrer', '-'),
               json.dumps({}),
               'Raw Server Log', data.get('method', ''), data.get('uri', ''), data.get('status', '')))
    conn.commit()
    conn.close()
    return jsonify({"status": "ok"})

@app.route('/api/admin/login', methods=['POST'])
def login():
    """
    Admin authentication endpoint. Requires a single-use OTP generated
    directly on the system's terminal.
    """
    data = request.json
    username = data.get('username')
    otp_input = data.get('otp')
    
    if username != 'admin':
        time.sleep(1.0)  # Slow down enumeration attempts
        return jsonify({"error": "Unauthorized"}), 401
    
    if not os.path.exists(OTP_FILE):
        return jsonify({"error": "No OTP active. Generate one in terminal."}), 401
        
    with open(OTP_FILE, 'r') as f:
        stored_otp = f.read().strip()
    
    if otp_input == stored_otp:
        # Immediately destroy OTP to prevent replay attacks
        try:
            os.remove(OTP_FILE)
        except OSError:
            pass
        
        # Generate a cryptographically secure, dynamic session token
        session_token = secrets.token_hex(32)
        active_sessions.add(session_token)
        
        resp = make_response(jsonify({"status": "success"}))
        # Use secure=True, HttpOnly, and SameSite=Strict to secure the admin session cookie
        resp.set_cookie('admin_session', session_token, httponly=True, samesite='Strict', secure=True)
        return resp
    else:
        time.sleep(1.5)  # Throttling to prevent brute forcing
        return jsonify({"error": "Invalid OTP"}), 401

@app.route('/api/admin/data', methods=['GET'])
def get_data():
    """
    Fetches the collected telemetry logs. Secured using dynamic random session token verification.
    """
    session_token = request.cookies.get('admin_session')
    if not session_token or session_token not in active_sessions:
        return jsonify({"error": "Unauthorized"}), 401
        
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT * FROM visitors ORDER BY timestamp DESC LIMIT 2000")
    rows = c.fetchall()
    conn.close()
    
    result = []
    for row in rows:
        result.append({
            "id": row[0],
            "timestamp": row[1],
            "ip": row[2],
            "city": row[3],
            "country": row[4],
            "lat": row[5],
            "lon": row[6],
            "asn": row[7],
            "isp": row[8],
            "user_agent": row[9],
            "fingerprint_hash": row[10],
            "referrer": row[11],
            "raw_fingerprint": json.loads(row[12]) if row[12] else {},
            "hit_type": row[13],
            "method": row[14],
            "uri": row[15],
            "status": row[16]
        })
    return jsonify(result)

if __name__ == '__main__':
    # Listen only on localhost. Nginx serves as the secure reverse proxy.
    app.run(port=5000)
