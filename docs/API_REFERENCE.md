# INGRES Groundwater ChatBOT - API Reference

This document provides comprehensive API documentation for the INGRES Groundwater ChatBOT system.

## 🌐 Base URL

```
Development: http://localhost:8000
Production: https://api.ingres-groundwater.com
```

## 🔐 Authentication

### JWT Token Authentication
Most endpoints require authentication using JWT tokens.

```http
Authorization: Bearer <your-jwt-token>
```

### Getting a Token
```http
POST /api/auth/login
Content-Type: application/json

{
  "username": "your-username",
  "password": "your-password"
}
```

## 📊 Chat API

### Send Message
Send a message to the chatbot and receive a response.

```http
POST /api/chat/
Content-Type: application/json

{
  "message": "Show groundwater levels in Punjab for 2023",
  "language": "en",
  "session_id": "optional-session-id",
  "conversation_history": []
}
```

**Response:**
```json
{
  "response": "Based on the available data, here are the groundwater levels in Punjab for 2023...",
  "session_id": "uuid-session-id",
  "language": "en",
  "confidence": 0.95,
  "intent": "data_query",
  "entities": {
    "state": "Punjab",
    "year": 2023,
    "parameter": "water_level"
  },
  "visualization": {
    "type": "chart",
    "title": "Groundwater Levels in Punjab (2023)",
    "data": { ... }
  },
  "sources": ["CGWB", "State Board"],
  "response_time": 1.2
}
```

### Get Chat Session
Retrieve details of a specific chat session.

```http
GET /api/chat/sessions/{session_id}
```

**Response:**
```json
{
  "id": "session-uuid",
  "user_id": 123,
  "language": "en",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00Z",
  "last_activity": "2024-01-01T12:00:00Z",
  "message_count": 15
}
```

### Get Chat Messages
Retrieve messages from a chat session.

```http
GET /api/chat/sessions/{session_id}/messages?limit=50&offset=0
```

**Response:**
```json
[
  {
    "id": "message-uuid",
    "content": "Show groundwater data in Punjab",
    "sender": "user",
    "timestamp": "2024-01-01T10:00:00Z",
    "language": "en",
    "visualization": null
  },
  {
    "id": "message-uuid-2",
    "content": "Here is the groundwater data for Punjab...",
    "sender": "bot",
    "timestamp": "2024-01-01T10:00:02Z",
    "language": "en",
    "visualization": { ... }
  }
]
```

### Analyze Query
Analyze a query without generating a full response.

```http
POST /api/chat/analyze
Content-Type: application/json

{
  "message": "Show groundwater levels in Punjab",
  "language": "en"
}
```

**Response:**
```json
{
  "intent": "data_query",
  "confidence": 0.9,
  "entities": {
    "state": "Punjab",
    "parameter": "water_level"
  },
  "suggested_visualization": "chart"
}
```

## 🗄️ Data API

### Get Groundwater Stations
Retrieve groundwater monitoring stations.

```http
GET /api/data/stations?state=Punjab&district=Amritsar&limit=100&offset=0
```

**Query Parameters:**
- `state` (optional): Filter by state
- `district` (optional): Filter by district
- `is_active` (optional): Filter by active status (default: true)
- `limit` (optional): Number of results (default: 100, max: 1000)
- `offset` (optional): Number of results to skip (default: 0)

**Response:**
```json
[
  {
    "id": 1,
    "station_id": "GW001",
    "name": "Punjab Monitoring Station 1",
    "state": "Punjab",
    "district": "Amritsar",
    "block": "Amritsar-I",
    "village": "Ranjit Avenue",
    "latitude": 31.6340,
    "longitude": 74.8723,
    "elevation": 234.5,
    "station_type": "observation"
  }
]
```

### Get Station Measurements
Retrieve measurements for a specific station.

```http
GET /api/data/stations/{station_id}/measurements?start_date=2023-01-01&end_date=2023-12-31&limit=100&offset=0
```

**Query Parameters:**
- `start_date` (optional): Start date (YYYY-MM-DD)
- `end_date` (optional): End date (YYYY-MM-DD)
- `limit` (optional): Number of results (default: 100, max: 1000)
- `offset` (optional): Number of results to skip (default: 0)

**Response:**
```json
[
  {
    "id": 1,
    "station_id": 1,
    "measurement_date": "2023-01-15T10:00:00Z",
    "water_level": 5.2,
    "water_level_quality": "good",
    "ph": 7.2,
    "electrical_conductivity": 450.0,
    "total_dissolved_solids": 320.0,
    "chloride": 45.0,
    "fluoride": 0.8,
    "nitrate": 12.0,
    "arsenic": 0.01,
    "iron": 0.3,
    "temperature": 25.0,
    "turbidity": 2.1,
    "data_source": "CGWB",
    "data_quality": "verified"
  }
]
```

### Get Recharge Data
Retrieve groundwater recharge data.

```http
GET /api/data/recharge?state=Punjab&year=2023&limit=100&offset=0
```

**Query Parameters:**
- `state` (optional): Filter by state
- `district` (optional): Filter by district
- `year` (optional): Filter by year
- `start_year` (optional): Start year for range
- `end_year` (optional): End year for range
- `limit` (optional): Number of results (default: 100, max: 1000)
- `offset` (optional): Number of results to skip (default: 0)

**Response:**
```json
[
  {
    "id": 1,
    "state": "Punjab",
    "district": "Amritsar",
    "block": "Amritsar-I",
    "year": 2023,
    "monsoon_recharge": 1250.5,
    "non_monsoon_recharge": 320.8,
    "total_recharge": 1571.3,
    "recharge_from_rainfall": 1200.0,
    "recharge_from_canals": 200.0,
    "recharge_from_tanks": 150.0,
    "recharge_from_other_sources": 21.3,
    "data_source": "CGWB"
  }
]
```

### Get Extraction Data
Retrieve groundwater extraction data.

```http
GET /api/data/extraction?state=Punjab&year=2023&limit=100&offset=0
```

**Query Parameters:**
- `state` (optional): Filter by state
- `district` (optional): Filter by district
- `year` (optional): Filter by year
- `start_year` (optional): Start year for range
- `end_year` (optional): End year for range
- `limit` (optional): Number of results (default: 100, max: 1000)
- `offset` (optional): Number of results to skip (default: 0)

**Response:**
```json
[
  {
    "id": 1,
    "state": "Punjab",
    "district": "Amritsar",
    "block": "Amritsar-I",
    "year": 2023,
    "domestic_extraction": 45.2,
    "industrial_extraction": 25.8,
    "irrigation_extraction": 1200.5,
    "total_extraction": 1271.5,
    "number_of_wells": 1250,
    "number_of_tubewells": 850,
    "data_source": "CGWB"
  }
]
```

### Execute Complex Query
Execute complex data queries with custom filters.

```http
POST /api/data/query
Content-Type: application/json

{
  "query_type": "comparison",
  "filters": {
    "states": ["Punjab", "Haryana"],
    "years": [2022, 2023],
    "parameters": ["water_level", "ph"]
  },
  "aggregation": "average",
  "group_by": ["state", "year"]
}
```

**Response:**
```json
{
  "query_type": "comparison",
  "results": [
    {
      "state": "Punjab",
      "year": 2023,
      "avg_water_level": 6.2,
      "avg_ph": 7.1,
      "record_count": 150
    }
  ],
  "metadata": {
    "total_records": 300,
    "execution_time": 0.5,
    "data_sources": ["CGWB"]
  }
}
```

### Get Data Summary
Retrieve summary statistics for groundwater data.

```http
GET /api/data/summary?state=Punjab&district=Amritsar&year=2023
```

**Response:**
```json
{
  "total_stations": 25,
  "total_measurements": 1250,
  "states_covered": 1,
  "districts_covered": 1,
  "average_water_level": 6.2,
  "average_ph": 7.1,
  "data_quality": {
    "verified": 1200,
    "unverified": 50
  },
  "latest_measurement": "2023-12-15T10:00:00Z"
}
```

### Get Geospatial Data
Retrieve geospatial data for mapping.

```http
GET /api/data/geospatial?bounds=28.0,76.0,32.0,80.0&zoom_level=8&data_type=stations
```

**Query Parameters:**
- `bounds` (optional): Bounding box (min_lat,min_lng,max_lat,max_lng)
- `zoom_level` (optional): Map zoom level (1-18, default: 6)
- `data_type` (required): Type of data (stations, measurements, recharge, extraction)

**Response:**
```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "geometry": {
        "type": "Point",
        "coordinates": [74.8723, 31.6340]
      },
      "properties": {
        "id": 1,
        "station_id": "GW001",
        "name": "Punjab Monitoring Station 1",
        "state": "Punjab",
        "district": "Amritsar",
        "water_level": 5.2,
        "ph": 7.2
      }
    }
  ],
  "metadata": {
    "total_features": 25,
    "bounds": [28.0, 76.0, 32.0, 80.0],
    "zoom_level": 8
  }
}
```

## 🔐 Authentication API

### Register User
Register a new user account.

```http
POST /api/auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "username": "username",
  "password": "password123",
  "full_name": "Full Name"
}
```

**Response:**
```json
{
  "id": 123,
  "email": "user@example.com",
  "username": "username",
  "full_name": "Full Name",
  "role": "public",
  "is_active": true,
  "is_verified": false,
  "created_at": "2024-01-01T00:00:00Z"
}
```

### Login User
Authenticate user and get access token.

```http
POST /api/auth/login
Content-Type: application/json

{
  "username": "username",
  "password": "password123"
}
```

**Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer",
  "expires_in": 1800,
  "user": {
    "id": 123,
    "email": "user@example.com",
    "username": "username",
    "full_name": "Full Name",
    "role": "public"
  }
}
```

### Get Current User
Get information about the current authenticated user.

```http
GET /api/auth/me
Authorization: Bearer <token>
```

**Response:**
```json
{
  "id": 123,
  "email": "user@example.com",
  "username": "username",
  "full_name": "Full Name",
  "role": "public",
  "is_active": true,
  "is_verified": true,
  "created_at": "2024-01-01T00:00:00Z",
  "last_login": "2024-01-01T12:00:00Z"
}
```

### Refresh Token
Refresh the access token.

```http
POST /api/auth/refresh
Authorization: Bearer <token>
```

**Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

### Logout User
Logout user and invalidate token.

```http
POST /api/auth/logout
Authorization: Bearer <token>
```

**Response:**
```json
{
  "message": "Logged out successfully"
}
```

## 🛠️ Admin API

### Get System Statistics
Get system statistics (admin only).

```http
GET /api/admin/stats
Authorization: Bearer <admin-token>
```

**Response:**
```json
{
  "total_users": 150,
  "active_sessions": 25,
  "total_stations": 1000,
  "total_measurements": 50000,
  "api_requests_today": 1250,
  "system_uptime": "7 days, 12 hours",
  "database_size": "2.5 GB"
}
```

### Get System Health
Get system health status (admin only).

```http
GET /api/admin/health
Authorization: Bearer <admin-token>
```

**Response:**
```json
{
  "status": "healthy",
  "database": "connected",
  "redis": "connected",
  "disk_usage": "45%",
  "memory_usage": "60%",
  "cpu_usage": "25%",
  "last_backup": "2024-01-01T02:00:00Z"
}
```

### Import Data
Import groundwater data from external sources (admin only).

```http
POST /api/admin/data/import
Authorization: Bearer <admin-token>
Content-Type: application/json

{
  "import_type": "stations",
  "file_name": "stations_2023.csv",
  "data": [
    {
      "station_id": "GW001",
      "name": "Station Name",
      "state": "Punjab",
      "district": "Amritsar",
      "latitude": 31.6340,
      "longitude": 74.8723
    }
  ]
}
```

**Response:**
```json
{
  "import_id": 123,
  "status": "success",
  "records_imported": 100,
  "records_failed": 0,
  "import_time": "2024-01-01T12:00:00Z"
}
```

## 📊 Response Formats

### Error Response
```json
{
  "error": {
    "code": 400,
    "message": "Validation Error",
    "details": [
      {
        "field": "email",
        "message": "Invalid email format"
      }
    ],
    "type": "ValidationError"
  }
}
```

### Pagination Response
```json
{
  "data": [...],
  "pagination": {
    "total": 1000,
    "page": 1,
    "per_page": 100,
    "pages": 10,
    "has_next": true,
    "has_prev": false
  }
}
```

### Visualization Response
```json
{
  "type": "chart",
  "title": "Groundwater Levels",
  "data": {
    "chartType": "line",
    "chartData": {
      "labels": ["Jan", "Feb", "Mar"],
      "datasets": [{
        "label": "Water Level",
        "data": [5.2, 5.8, 6.1],
        "borderColor": "#3b82f6"
      }]
    },
    "options": {
      "responsive": true,
      "plugins": {
        "title": {
          "display": true,
          "text": "Groundwater Levels Over Time"
        }
      }
    }
  },
  "description": "Line chart showing groundwater level trends"
}
```

## 🔄 Rate Limiting

### Limits
- **General API**: 100 requests per hour
- **Chat API**: 50 requests per hour
- **Admin API**: 200 requests per hour

### Headers
```http
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1640995200
```

### Rate Limit Exceeded
```json
{
  "error": {
    "code": 429,
    "message": "Rate limit exceeded",
    "type": "RateLimitError",
    "retry_after": 3600
  }
}
```

## 🌐 CORS Configuration

### Allowed Origins
- `http://localhost:3000`
- `http://localhost:3001`
- `https://ingres-groundwater.com`

### Allowed Methods
- GET
- POST
- PUT
- DELETE
- OPTIONS

### Allowed Headers
- Authorization
- Content-Type
- X-Requested-With

## 📝 SDK Examples

### Python
```python
import requests

# Send chat message
response = requests.post(
    'http://localhost:8000/api/chat/',
    json={
        'message': 'Show groundwater data in Punjab',
        'language': 'en'
    }
)

data = response.json()
print(data['response'])
```

### JavaScript
```javascript
// Send chat message
const response = await fetch('http://localhost:8000/api/chat/', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    message: 'Show groundwater data in Punjab',
    language: 'en'
  })
});

const data = await response.json();
console.log(data.response);
```

### cURL
```bash
# Send chat message
curl -X POST http://localhost:8000/api/chat/ \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Show groundwater data in Punjab",
    "language": "en"
  }'
```

## 🔍 Testing

### Health Check
```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T12:00:00Z"
}
```

### API Documentation
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

---

**Need Help?** Check the interactive API documentation at `/docs` or contact the development team.
