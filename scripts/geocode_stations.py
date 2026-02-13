import csv
import json
import requests
import time

def geocode_all_stations(input_csv, output_json):
    """
    Geocode all stations from CSV and save to JSON
    Improved version with better address handling
    """
    stations = []
    seen = set()
    
    print("Loading stations from CSV...")
    with open(input_csv, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            key = (row['Truckstop Name'], row['City'], row['State'])
            if key not in seen:
                seen.add(key)
                stations.append({
                    'name': row['Truckstop Name'],
                    'city': row['City'].strip(),
                    'state': row['State'],
                    'address': row['Address'],
                    'price': float(row['Retail Price']),
                    'lat': None,
                    'lon': None
                })
    
    print(f"Found {len(stations)} unique stations")
    print("Starting geocoding... This will take 2-3 hours")
    print("Progress will be saved every 100 stations")
    
    geocoded_count = 0
    failed_count = 0
    
    for i, station in enumerate(stations):
        # Try multiple address formats
        attempts = [
            f"{station['city']}, {station['state']}, USA",  # Just city/state (most reliable)
            f"{station['name']}, {station['city']}, {station['state']}, USA",  # With name
            f"{station['address']}, {station['city']}, {station['state']}, USA",  # Full address
        ]
        
        geocoded = False
        
        for attempt_location in attempts:
            try:
                url = "https://nominatim.openstreetmap.org/search"
                params = {
                    'q': attempt_location,
                    'format': 'json',
                    'limit': 1
                }
                headers = {
                    'User-Agent': 'FuelOptimizer/1.0'
                }
                
                response = requests.get(url, params=params, headers=headers, timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    if data:
                        station['lat'] = float(data[0]['lat'])
                        station['lon'] = float(data[0]['lon'])
                        geocoded_count += 1
                        geocoded = True
                        break  # Success! Stop trying
                    
            except Exception as e:
                continue
            
            # Rate limit between attempts
            time.sleep(1.1)
        
        if not geocoded:
            failed_count += 1
        
        # Progress update
        if (i + 1) % 100 == 0:
            success_rate = (geocoded_count / (i + 1)) * 100
            print(f"Progress: {i+1}/{len(stations)} - Geocoded: {geocoded_count}, Failed: {failed_count} ({success_rate:.1f}% success)")
            # Save intermediate progress
            with open(output_json, 'w') as f:
                json.dump(stations, f, indent=2)
        
        # Rate limit
        time.sleep(1.1)
    
    # Save final result
    with open(output_json, 'w') as f:
        json.dump(stations, f, indent=2)
    
    print(f"\nDONE!")
    print(f"Total stations: {len(stations)}")
    print(f"Successfully geocoded: {geocoded_count}")
    print(f"Failed: {failed_count}")
    print(f"Success rate: {geocoded_count/len(stations)*100:.1f}%")
    print(f"Saved to: {output_json}")

if __name__ == '__main__':
    geocode_all_stations('api/data/fuel_prices.csv', 'api/data/stations_geocoded1.json')
