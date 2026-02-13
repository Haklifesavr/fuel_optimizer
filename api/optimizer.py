import json
import requests
from geopy.distance import geodesic

class RouteOptimizer:
    MAX_RANGE = 500  # miles
    MPG = 10
    
    def __init__(self, json_path):
        """Load pre-geocoded stations from JSON"""
        with open(json_path, 'r') as f:
            self.stations = json.load(f)
        
        # Filter out stations without coordinates
        self.stations = [s for s in self.stations if s['lat'] is not None and s['lon'] is not None]
        
        # Group by state for faster filtering
        self.stations_by_state = {}
        for station in self.stations:
            state = station['state']
            if state not in self.stations_by_state:
                self.stations_by_state[state] = []
            self.stations_by_state[state].append(station)
        
        print(f"Loaded {len(self.stations)} geocoded stations")
    
    def _geocode(self, location):
        """Get coordinates for a location"""
        # Common cities (fast, no API calls)
        cities = {
            'phoenix': (33.4484, -112.0740),
            'las vegas': (36.1699, -115.1398),
            'los angeles': (34.0522, -118.2437),
            'new york': (40.7128, -74.0060),
            'chicago': (41.8781, -87.6298),
            'dallas': (32.7767, -96.7970),
            'houston': (29.7604, -95.3698),
            'miami': (25.7617, -80.1918),
            'seattle': (47.6062, -122.3321),
            'san francisco': (37.7749, -122.4194),
        }
        
        location_lower = location.lower()
        for city, coords in cities.items():
            if city in location_lower:
                return coords
        
        # Try API
        try:
            url = "https://nominatim.openstreetmap.org/search"
            params = {'q': location, 'format': 'json', 'limit': 1}
            headers = {'User-Agent': 'FuelOptimizer/1.0'}
            
            response = requests.get(url, params=params, headers=headers, timeout=5)
            if response.status_code == 200:
                data = response.json()
                if data:
                    return (float(data[0]['lat']), float(data[0]['lon']))
        except:
            pass
        
        return None
    
    def _get_route_distance(self, start_coords, end_coords):
        """Calculate distance between two points"""
        return geodesic(start_coords, end_coords).miles * 1.3
    
    def _get_states_on_route(self, start, end):
        """Extract states from start/end locations"""
        states = set()
        
        for location in [start, end]:
            parts = location.upper().split(',')
            if len(parts) >= 2:
                state = parts[-1].strip().split()[0][:2]
                states.add(state)
        
        # Add common corridor states based on endpoints
        states.update(['CA', 'AZ', 'NM', 'TX', 'OK', 'KS', 'MO', 'IL', 'IN', 'OH', 'PA', 'NY', 'NV', 'UT', 'CO'])
        
        return list(states)
    
    def _find_stations_near(self, lat, lon, states, max_distance=50):
        """Find stations near a point - FAST because all are pre-geocoded"""
        nearby = []
        point = (lat, lon)
        
        # Only search relevant states
        for state in states:
            if state not in self.stations_by_state:
                continue
                
            for station in self.stations_by_state[state]:
                station_point = (station['lat'], station['lon'])
                distance = geodesic(point, station_point).miles
                
                if distance <= max_distance:
                    nearby.append((station, distance))
        
        # Sort by price (cheapest first)
        nearby.sort(key=lambda x: x[0]['price'])
        return nearby
    
    def optimize(self, start, end):
        """Main optimization function - FAST with pre-geocoded data"""
        # Get coordinates (only 2 API calls)
        start_coords = self._geocode(start)
        end_coords = self._geocode(end)
        
        if not start_coords or not end_coords:
            raise Exception("Could not geocode start or end location")
        
        # Calculate route distance
        total_distance = self._get_route_distance(start_coords, end_coords)
        
        # Get states on route
        states = self._get_states_on_route(start, end)
        
        print(f"Route: {total_distance:.1f} miles through states: {states}")
        
        # Find fuel stops
        fuel_stops = []
        current_distance = 0
        total_cost = 0
        total_gallons = 0
        
        while current_distance + self.MAX_RANGE < total_distance:
            # Find point along route where we need to stop
            target_distance = current_distance + self.MAX_RANGE - 50  # Stop before limit
            fraction = target_distance / total_distance
            
            # Interpolate coordinates
            stop_lat = start_coords[0] + (end_coords[0] - start_coords[0]) * fraction
            stop_lon = start_coords[1] + (end_coords[1] - start_coords[1]) * fraction
            
            print(f"Looking for station at {target_distance:.0f} miles...")
            
            # Find nearby stations (FAST - no geocoding needed!)
            nearby = self._find_stations_near(stop_lat, stop_lon, states, 30)
            
            if not nearby:
                # Expand search
                nearby = self._find_stations_near(stop_lat, stop_lon, states, 75)
            
            if nearby:
                station, dist_to_station = nearby[0]
                
                # Calculate fuel needed
                distance_segment = min(self.MAX_RANGE, total_distance - current_distance)
                gallons = distance_segment / self.MPG
                cost = gallons * station['price']
                
                fuel_stops.append({
                    'station': {
                        'name': station['name'],
                        'city': station['city'],
                        'state': station['state'],
                        'address': station['address'],
                        'price': round(station['price'], 3),
                        'latitude': station['lat'],
                        'longitude': station['lon']
                    },
                    'distance_from_start': round(target_distance, 2),
                    'gallons_needed': round(gallons, 2),
                    'fuel_cost': round(cost, 2),
                    'distance_to_station': round(dist_to_station, 2)
                })
                
                total_cost += cost
                total_gallons += gallons
                current_distance = target_distance
                
                print(f"  Found: {station['name']} in {station['city']}, {station['state']} - ${station['price']:.3f}/gal")
            else:
                print(f"  No stations found, skipping...")
                current_distance += self.MAX_RANGE
        
        # Calculate remaining fuel
        remaining = total_distance - current_distance
        if remaining > 0:
            remaining_gallons = remaining / self.MPG
            if fuel_stops:
                last_price = fuel_stops[-1]['station']['price']
                total_cost += remaining_gallons * last_price
            total_gallons += remaining_gallons
        
        return {
            'route': {
                'start_address': start,
                'end_address': end,
                'total_distance_miles': round(total_distance, 2),
                'total_duration_hours': round(total_distance / 60, 2),
                'encoded_polyline': f'route_{start}_{end}',
                'bounds': {
                    'northeast': {
                        'lat': max(start_coords[0], end_coords[0]),
                        'lng': max(start_coords[1], end_coords[1])
                    },
                    'southwest': {
                        'lat': min(start_coords[0], end_coords[0]),
                        'lng': min(start_coords[1], end_coords[1])
                    }
                }
            },
            'fuel_stops': fuel_stops,
            'summary': {
                'total_fuel_cost': round(total_cost, 2),
                'total_gallons': round(total_gallons, 2),
                'number_of_stops': len(fuel_stops),
                'vehicle_mpg': self.MPG,
                'vehicle_range': self.MAX_RANGE
            }
        }
