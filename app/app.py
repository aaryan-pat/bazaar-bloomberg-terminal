"""
Hypixel Skyblock Bazaar Terminal - Flask Backend
Run: python app.py
Then open: http://localhost:5000
"""

from flask import Flask, jsonify, send_from_directory
import urllib.request
import json
import os
import time

app = Flask(__name__, static_folder='static')

BAZAAR_URL = "https://api.hypixel.net/v2/skyblock/bazaar"
ITEMS_URL  = "https://api.hypixel.net/v2/resources/skyblock/items"

# Cache NPC prices — they rarely change, refresh every 10 minutes
_npc_cache = {}
_npc_cache_time = 0

def fetch_url(url):
    req = urllib.request.Request(url, headers={"User-Agent": "SkyblockTerminal/1.0"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode())

def get_npc_prices():
    global _npc_cache, _npc_cache_time
    if time.time() - _npc_cache_time < 600 and _npc_cache:
        return _npc_cache
    data = fetch_url(ITEMS_URL)
    prices = {}
    for item in data.get("items", []):
        npc_price = item.get("npc_sell_price")
        if npc_price:
            prices[item["id"]] = npc_price
    _npc_cache = prices
    _npc_cache_time = time.time()
    return prices

@app.route("/")
def index():
    return send_from_directory("static", "index.html")

@app.route("/api/bazaar")
def bazaar():
    try:
        data = fetch_url(BAZAAR_URL)
        return jsonify(data)
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/api/npc")
def npc():
    try:
        prices = get_npc_prices()
        return jsonify({"success": True, "prices": prices})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

if __name__ == "__main__":
    os.makedirs("static", exist_ok=True)
    print("\n╔══════════════════════════════════════╗")
    print("║   SB//TERMINAL  —  Bazaar Monitor    ║")
    print("╠══════════════════════════════════════╣")
    print("║  Open: http://localhost:5000          ║")
    print("║  Stop: Ctrl+C                         ║")
    print("╚══════════════════════════════════════╝\n")
    app.run(debug=False, port=5000)