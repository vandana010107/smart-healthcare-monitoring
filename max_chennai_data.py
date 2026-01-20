from flask import Flask, jsonify
from flask_cors import CORS
import requests
from datetime import datetime

app = Flask(__name__)
CORS(app)
AQI_TOKEN = 'demo'  # aqicn.org free token

@app.route('/max_chennai')
def max_chennai():
    result = {
        'city': 'Chennai',
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S IST'),
        'data_sources': []
    }
    
    # 🌡️ 1-4: WEATHER (Open-Meteo - LIVE)
    w_url = 'https://api.open-meteo.com/v1/forecast?latitude=13.0827&longitude=80.2707&current=temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,pressure_msl,wind_speed_10m&timezone=Asia/Kolkata'
    weather = requests.get(w_url).json()['current']
    result['data_sources'].append({
        'source': 'Open-Meteo Weather',
        'temp_c': round(weather['temperature_2m'], 1),
        'feels_like': round(weather['apparent_temperature'], 1),
        'humidity_pct': weather['relative_humidity_2m'],
        'rain_mm': weather['precipitation'],
        'pressure_hpa': weather['pressure_msl'],
        'wind_kmh': weather['wind_speed_10m']
    })
    
    # 🔥 5-8: AQI STATIONS (4 LIVE Chennai locations)
    stations = {
        '13738': 'Perungudi', '13739': 'Kodungaiyur', 
        '13740': 'Velachery', '13741': 'Manali'
    }
    for sid, name in stations.items():
        try:
            url = f'https://api.waqi.info/feed/@{sid}/?token={AQI_TOKEN}'
            aqi_data = requests.get(url, timeout=5).json()
            result['data_sources'].append({
                'source': f'AQICN-{name}',
                'aqi_index': aqi_data['data']['aqi'],
                'pm25': aqi_data['data'].get('iaqi', {}).get('pm25v', 'N/A'),
                'station_location': name
            })
        except:
            result['data_sources'].append({'source': f'{name}-ERROR', 'status': 'Get AQICN token'})
    
    # ☀️ 9-10: UV INDEX (LIVE)
    uv_url = 'https://api.open-meteo.com/v1/forecast?latitude=13.0827&longitude=80.2707&current=uv_index&timezone=Asia/Kolkata'
    uv_data = requests.get(uv_url).json()['current']
    result['data_sources'].append({
        'source': 'Open-Meteo UV',
        'uv_index': uv_data['uv_index'],
        'risk_level': 'HIGH' if uv_data['uv_index'] > 6 else 'MODERATE'
    })
    
    # 🌊 11-12: SEA CONDITIONS (Chennai coast - healthcare relevant)
    sea_url = 'https://api.open-meteo.com/v1/forecast?latitude=13.0827&longitude=80.2707&hourly=wave_height&current_weather=true&timezone=Asia/Kolkata'
    sea_data = requests.get(sea_url).json()
    result['data_sources'].append({
        'source': 'Chennai Sea Conditions',
        'wave_height_m': sea_data['hourly']['wave_height'][0],
        'health_note': 'High waves = respiratory stress from sea spray'
    })
    
    return jsonify(result)

if __name__ == '__main__':
    print("📊 MAX CHENNAI LIVE DATA → http://localhost:5000/max_chennai")
    app.run(debug=True, port=5000)
