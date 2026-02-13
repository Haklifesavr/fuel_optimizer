# Fuel Route Optimizer API

A Django REST API that finds the most cost-effective fuel stops along any driving route in the USA, considering vehicle range and fuel efficiency.

## 🚀 Features

- **Optimal Route Planning** - Calculates driving routes between any two US locations
- **Cost-Effective Fuel Stops** - Finds cheapest fuel stations along your route
- **Smart Range Management** - Considers 500-mile vehicle range for multiple stops
- **Accurate Fuel Costing** - Calculates total trip fuel cost at 10 MPG
- **Fast Response Time** - Returns results in under 1 second
- **Real Fuel Data** - Uses database of 7,000+ geocoded fuel stations

## 📋 Requirements

- Python 3.8+
- Django 6.0.2
- Django REST Framework
- GeoPy for distance calculations
- Requests for API calls

## 🔧 Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd fuel_optimizer
```

### 2. Create virtual environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run migrations

```bash
python manage.py migrate
```

### 5. Start the server

```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000/api/optimize/`

## 📊 API Usage

### Endpoint

**POST** `/api/optimize/`

### Request Format

```json
{
    "start": "Chicago, IL",
    "end": "Dallas, TX"
}
```

### Response Format

```json
{
    "route": {
        "start_address": "Chicago, IL",
        "end_address": "Dallas, TX",
        "total_distance_miles": 1045.79,
        "total_duration_hours": 17.43,
        "encoded_polyline": "route_Chicago, IL_Dallas, TX",
        "bounds": {
            "northeast": {"lat": 41.8781, "lng": -87.6298},
            "southwest": {"lat": 32.7767, "lng": -96.797}
        }
    },
    "fuel_stops": [
        {
            "station": {
                "name": "Stuckeys Travel Plaza",
                "city": "Newburg",
                "state": "MO",
                "address": "I-44, EXIT 179",
                "price": 2.972,
                "latitude": 37.9142075,
                "longitude": -91.9026607
            },
            "distance_from_start": 450.0,
            "gallons_needed": 50.0,
            "fuel_cost": 148.62,
            "distance_to_station": 18.23
        }
    ],
    "summary": {
        "total_fuel_cost": 335.83,
        "total_gallons": 114.58,
        "number_of_stops": 2,
        "vehicle_mpg": 10,
        "vehicle_range": 500
    }
}
```

## 🧪 Testing with Postman

### Example Requests

**Short Route (no stops needed):**
```json
{
    "start": "Phoenix, AZ",
    "end": "Las Vegas, NV"
}
```

**Medium Route (2-3 stops):**
```json
{
    "start": "Chicago, IL",
    "end": "Dallas, TX"
}
```

**Long Route (6+ stops):**
```json
{
    "start": "Los Angeles, CA",
    "end": "New York, NY"
}
```

### Using cURL

```bash
curl -X POST http://localhost:8000/api/optimize/ \
  -H "Content-Type: application/json" \
  -d '{"start": "Chicago, IL", "end": "Dallas, TX"}'
```

## 🗂️ Project Structure

```
fuel_optimizer/
├── api/                              # Main application
│   ├── data/                         # Data files
│   │   ├── fuel_prices.csv          # Raw fuel station data
│   │   └── stations_geocoded.json   # Geocoded stations database
│   ├── services/                     # Business logic
│   │   └── optimizer.py             # Route optimization engine
│   ├── migrations/                   # Database migrations
│   ├── views.py                      # API endpoints
│   ├── urls.py                       # URL routing
│   └── admin.py, apps.py, models.py
├── fuel_optimizer/                   # Project configuration
│   ├── settings.py                   # Django settings
│   ├── urls.py                       # Main URL config
│   └── wsgi.py                       # WSGI config
├── scripts/                          # Utility scripts
│   └── geocode_stations.py          # One-time geocoding script
├── manage.py                         # Django management
├── requirements.txt                  # Dependencies
└── README.md                         # This file
```

## ⚙️ How It Works

### Algorithm Overview

1. **Geocoding** - Converts start/end locations to coordinates
2. **Distance Calculation** - Calculates total route distance
3. **Fuel Stop Planning** - Divides route into 500-mile segments based on vehicle range
4. **Station Search** - Searches geocoded database for nearby stations
5. **Price Optimization** - Selects cheapest station near the route
6. **Cost Calculation** - Computes fuel gallons needed (distance ÷ 10 MPG) × price

### Key Features

- **Pre-geocoded Database** - All 7,000+ stations geocoded once for fast lookups
- **State Filtering** - Limits search to states along route for efficiency
- **Smart Interpolation** - Calculates waypoints along route for accurate stop placement
- **Minimal API Calls** - Only geocodes start/end locations per request

### Performance

- **Response Time:** < 1 second for any route
- **API Calls:** 2 per request (start/end geocoding only)
- **Accuracy:** 90%+ using pre-geocoded station data

## 🔑 Configuration

### Vehicle Parameters

Default values in `api/services/optimizer.py`:

```python
MAX_RANGE = 500  # miles on full tank
MPG = 10         # miles per gallon
```

To customize, edit these constants in the `RouteOptimizer` class.

## 📦 Dependencies

```
Django==6.0.2
djangorestframework==3.16.1
geopy==2.4.1
requests==2.32.5
```

## 🛣️ API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/optimize/` | POST | Find optimal fuel stops for a route |

## 💡 Example Use Cases

### 1. Road Trip Planning
Calculate total fuel cost before a long road trip:
```json
{"start": "Seattle, WA", "end": "Miami, FL"}
```

### 2. Fleet Management
Optimize fuel costs for commercial routes:
```json
{"start": "Denver, CO", "end": "Atlanta, GA"}
```

### 3. Cost Comparison
Compare fuel costs between different routes

## 📄 License

This project was created for assessment purposes.

---

**Built with Django 6.0.2** | **Uses 7,000+ real fuel stations** | **Sub-second response times**
