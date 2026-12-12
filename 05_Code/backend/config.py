"""Configuration and constants for Konkan Krishi AI.
Strictly bounded to the 5 agricultural districts of the Konkan Agro-Climatic Zone.
"""

from __future__ import annotations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "outputs" / "backend"

PROJECTED_CRS = "EPSG:32643"
WEB_CRS = "EPSG:4326"

# Strictly 5 Konkan Districts
KONKAN_DISTRICTS = ["Palghar", "Thane", "Raigarh", "Ratnagiri", "Sindhudurg"]

# Display names (Raigarh is commonly called Raigad)
DISTRICT_DISPLAY = {
    "Palghar": "Palghar (पालघर)",
    "Thane": "Thane (ठाणे)",
    "Raigarh": "Raigad (रायगड)",
    "Ratnagiri": "Ratnagiri (रत्नागिरी)",
    "Sindhudurg": "Sindhudurg (सिंधुदुर्ग)"
}

# Normal annual monsoon rainfall baselines (mm) by Konkan district
DISTRICT_ANNUAL_RAINFALL_MM = {
    "Palghar": 2450.0,
    "Thane": 2600.0,
    "Raigarh": 3150.0,
    "Ratnagiri": 3350.0,
    "Sindhudurg": 3250.0,
}

# Taluka Centroids (Latitude, Longitude) for rapid geographic zooming & fallback lookups
TALUKA_CENTROIDS = {
    # Palghar (7)
    "Dahanu": {"district": "Palghar", "lat": 19.9729, "lon": 72.7328},
    "Jawhar": {"district": "Palghar", "lat": 19.9077, "lon": 73.2307},
    "Mokhada": {"district": "Palghar", "lat": 19.9367, "lon": 73.3421},
    "Palghar": {"district": "Palghar", "lat": 19.6967, "lon": 72.7699},
    "Talasari": {"district": "Palghar", "lat": 20.1294, "lon": 72.9238},
    "Vada": {"district": "Palghar", "lat": 19.6547, "lon": 73.1384},
    "Vikramgad": {"district": "Palghar", "lat": 19.7997, "lon": 73.0963},

    # Thane (7)
    "Ambarnath": {"district": "Thane", "lat": 19.1864, "lon": 73.1919},
    "Bhiwandi": {"district": "Thane", "lat": 19.2967, "lon": 73.0631},
    "Kalyan": {"district": "Thane", "lat": 19.2437, "lon": 73.1355},
    "Murbad": {"district": "Thane", "lat": 19.2514, "lon": 73.4005},
    "Shahapur": {"district": "Thane", "lat": 19.4529, "lon": 73.3308},
    "Thane": {"district": "Thane", "lat": 19.2183, "lon": 72.9781},
    "Ulhasnagar": {"district": "Thane", "lat": 19.2215, "lon": 73.1645},

    # Raigad (13)
    "Alibag": {"district": "Raigarh", "lat": 18.6584, "lon": 72.8773},
    "Karjat": {"district": "Raigarh", "lat": 18.9102, "lon": 73.3283},
    "Khalapur": {"district": "Raigarh", "lat": 18.8247, "lon": 73.2847},
    "Mangaon": {"district": "Raigarh", "lat": 18.2528, "lon": 73.2872},
    "Mhasla": {"district": "Raigarh", "lat": 18.1322, "lon": 73.1189},
    "Panvel": {"district": "Raigarh", "lat": 18.9894, "lon": 73.1175},
    "Pen": {"district": "Raigarh", "lat": 18.7356, "lon": 73.0934},
    "Roha": {"district": "Raigarh", "lat": 18.4385, "lon": 73.1197},
    "Shrivardhan": {"district": "Raigarh", "lat": 18.0336, "lon": 73.0183},
    "Tala": {"district": "Raigarh", "lat": 18.2392, "lon": 73.1969},
    "Uran": {"district": "Raigarh", "lat": 18.8778, "lon": 72.9328},
    "Mahad": {"district": "Raigarh", "lat": 18.0827, "lon": 73.4188},
    "Poladpur": {"district": "Raigarh", "lat": 17.9806, "lon": 73.4681},

    # Ratnagiri (8)
    "Chiplun": {"district": "Ratnagiri", "lat": 17.5323, "lon": 73.5183},
    "Dapoli": {"district": "Ratnagiri", "lat": 17.7600, "lon": 73.1800},
    "Guhagar": {"district": "Ratnagiri", "lat": 17.4839, "lon": 73.1953},
    "Lanja": {"district": "Ratnagiri", "lat": 16.8522, "lon": 73.5544},
    "Mandangad": {"district": "Ratnagiri", "lat": 17.9833, "lon": 73.2500},
    "Rajapur": {"district": "Ratnagiri", "lat": 16.6575, "lon": 73.5175},
    "Ratnagiri": {"district": "Ratnagiri", "lat": 16.9902, "lon": 73.3120},
    "Sangameshwar": {"district": "Ratnagiri", "lat": 17.1894, "lon": 73.5489},

    # Sindhudurg (8)
    "Devgad": {"district": "Sindhudurg", "lat": 16.3767, "lon": 73.3833},
    "Dodamarg": {"district": "Sindhudurg", "lat": 15.7833, "lon": 73.9667},
    "Kankavli": {"district": "Sindhudurg", "lat": 16.2700, "lon": 73.7100},
    "Kudal": {"district": "Sindhudurg", "lat": 16.0100, "lon": 73.6900},
    "Malwan": {"district": "Sindhudurg", "lat": 16.0600, "lon": 73.4700},
    "Sawantwadi": {"district": "Sindhudurg", "lat": 15.9042, "lon": 73.8197},
    "Vaibhavvadi": {"district": "Sindhudurg", "lat": 16.5167, "lon": 73.7333},
    "Vengurla": {"district": "Sindhudurg", "lat": 15.8600, "lon": 73.6300}
}

