# INGRES Groundwater ChatBOT - Setup Guide

This guide provides detailed instructions for setting up the INGRES Groundwater ChatBOT system.

## 📋 Prerequisites

### System Requirements
- **Operating System**: Linux, macOS, or Windows
- **RAM**: Minimum 8GB (16GB recommended)
- **Storage**: 20GB free space
- **CPU**: 4 cores (8 cores recommended)

### Software Requirements
- **Docker**: Version 20.10 or higher
- **Docker Compose**: Version 2.0 or higher
- **Git**: Latest version
- **Python**: 3.11+ (for local development)
- **Node.js**: 18+ (for local development)

### API Keys (Optional but Recommended)
- OpenAI API key for AI features
- Mapbox access token for maps
- HuggingFace API key for translation

## 🚀 Installation Methods

### Method 1: Docker (Recommended)

#### Step 1: Clone Repository
```bash
git clone <repository-url>
cd Hakathon.project
```

#### Step 2: Environment Configuration
```bash
# Copy environment template
cp env.example .env

# Edit configuration
nano .env
```

#### Step 3: Start Services
```bash
# Start all services
docker-compose up -d

# Check status
docker-compose ps
```

#### Step 4: Verify Installation
```bash
# Check logs
docker-compose logs backend
docker-compose logs frontend

# Test API
curl http://localhost:8000/health

# Test frontend
curl http://localhost:3000
```

### Method 2: Local Development

#### Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
export DATABASE_URL="postgresql://user:pass@localhost:5432/ingres_groundwater"
export OPENAI_API_KEY="your-api-key"

# Run database migrations
alembic upgrade head

# Start server
uvicorn main:app --reload
```

#### Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Set environment variables
export NEXT_PUBLIC_API_URL="http://localhost:8000"

# Start development server
npm run dev
```

#### Database Setup
```bash
# Install PostgreSQL with PostGIS
sudo apt-get install postgresql postgresql-contrib postgis

# Create database
sudo -u postgres createdb ingres_groundwater

# Enable PostGIS
sudo -u postgres psql -d ingres_groundwater -c "CREATE EXTENSION postgis;"

# Run schema
psql -U postgres -d ingres_groundwater -f database/schema.sql
```

## 🔧 Configuration

### Environment Variables

#### Required Variables
```bash
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/ingres_groundwater

# Security
SECRET_KEY=your-secret-key-change-in-production
```

#### Optional Variables
```bash
# AI Features
OPENAI_API_KEY=your-openai-api-key
HUGGINGFACE_API_KEY=your-huggingface-api-key

# Maps
MAPBOX_ACCESS_TOKEN=your-mapbox-token

# Redis (for caching)
REDIS_URL=redis://localhost:6379/0
```

### Database Configuration

#### PostgreSQL Setup
```sql
-- Create user
CREATE USER ingres_user WITH PASSWORD 'ingres_password';

-- Create database
CREATE DATABASE ingres_groundwater OWNER ingres_user;

-- Grant permissions
GRANT ALL PRIVILEGES ON DATABASE ingres_groundwater TO ingres_user;
```

#### PostGIS Extension
```sql
-- Connect to database
\c ingres_groundwater

-- Enable PostGIS
CREATE EXTENSION postgis;
CREATE EXTENSION postgis_topology;
```

## 📊 Data Import

### Import Sample Data
```bash
# Import stations
python database/ingestion_scripts/import_stations.py \
    database/sample_data/sample_stations.csv \
    --database-url postgresql://ingres_user:ingres_password@localhost:5432/ingres_groundwater

# Import measurements
python database/ingestion_scripts/import_measurements.py \
    database/sample_data/sample_measurements.csv \
    --database-url postgresql://ingres_user:ingres_password@localhost:5432/ingres_groundwater
```

### Import Custom Data

#### CSV Format Requirements

**Stations CSV:**
```csv
station_id,name,state,district,block,village,latitude,longitude,elevation,station_type,is_active
GW001,Station Name,Punjab,Amritsar,Block,Village,31.6340,74.8723,234.5,observation,true
```

**Measurements CSV:**
```csv
station_id,measurement_date,water_level,water_level_quality,ph,electrical_conductivity,total_dissolved_solids,chloride,fluoride,nitrate,arsenic,iron,temperature,turbidity,data_source,data_quality,remarks
GW001,2023-01-15 10:00:00,5.2,good,7.2,450.0,320.0,45.0,0.8,12.0,0.01,0.3,25.0,2.1,CGWB,verified,Good quality
```

## 🔐 Security Setup

### JWT Configuration
```bash
# Generate secret key
python -c "import secrets; print(secrets.token_urlsafe(32))"

# Set in environment
SECRET_KEY=your-generated-secret-key
```

### SSL/TLS Setup (Production)
```bash
# Generate SSL certificates
openssl req -x509 -newkey rsa:4096 -keyout nginx/ssl/key.pem -out nginx/ssl/cert.pem -days 365 -nodes

# Update nginx configuration
# Uncomment HTTPS section in nginx/nginx.conf
```

### Firewall Configuration
```bash
# Allow required ports
sudo ufw allow 80
sudo ufw allow 443
sudo ufw allow 22

# Enable firewall
sudo ufw enable
```

## 🧪 Testing Setup

### Unit Tests
```bash
# Backend tests
cd backend
pytest tests/ -v

# Frontend tests
cd frontend
npm test
```

### Integration Tests
```bash
# Start test environment
docker-compose -f docker-compose.test.yml up --abort-on-container-exit

# Run API tests
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Show groundwater data in Punjab", "language": "en"}'
```

## 📈 Performance Optimization

### Database Optimization
```sql
-- Create additional indexes
CREATE INDEX idx_measurements_water_level ON groundwater_measurements(water_level);
CREATE INDEX idx_measurements_ph ON groundwater_measurements(ph);

-- Analyze tables
ANALYZE groundwater_stations;
ANALYZE groundwater_measurements;
```

### Application Optimization
```bash
# Enable Redis caching
export REDIS_URL=redis://localhost:6379/0

# Set worker processes
export WORKERS=4

# Enable gzip compression
export ENABLE_GZIP=true
```

## 🔍 Troubleshooting

### Common Issues

#### 1. Database Connection Error
```bash
# Check PostgreSQL status
sudo systemctl status postgresql

# Check connection
psql -U ingres_user -d ingres_groundwater -c "SELECT 1;"

# Check logs
sudo tail -f /var/log/postgresql/postgresql-*.log
```

#### 2. API Key Issues
```bash
# Test OpenAI API
curl -H "Authorization: Bearer $OPENAI_API_KEY" \
  https://api.openai.com/v1/models

# Test Mapbox API
curl "https://api.mapbox.com/geocoding/v5/mapbox.places/delhi.json?access_token=$MAPBOX_ACCESS_TOKEN"
```

#### 3. Port Conflicts
```bash
# Check port usage
sudo netstat -tulpn | grep :8000
sudo netstat -tulpn | grep :3000

# Change ports in docker-compose.yml
```

#### 4. Memory Issues
```bash
# Check memory usage
docker stats

# Increase Docker memory limit
# In Docker Desktop settings
```

### Log Analysis
```bash
# Backend logs
docker-compose logs -f backend

# Frontend logs
docker-compose logs -f frontend

# Database logs
docker-compose logs -f postgres

# All logs
docker-compose logs -f
```

## 🚀 Production Deployment

### Environment Preparation
```bash
# Set production environment
export ENVIRONMENT=production
export DEBUG=false

# Use production database
export DATABASE_URL=postgresql://prod_user:prod_pass@prod_host:5432/ingres_groundwater

# Enable SSL
export SSL_ENABLED=true
```

### Docker Production Build
```bash
# Build production images
docker-compose -f docker-compose.prod.yml build

# Deploy
docker-compose -f docker-compose.prod.yml up -d

# Scale services
docker-compose -f docker-compose.prod.yml up -d --scale backend=3
```

### Monitoring Setup
```bash
# Install monitoring tools
docker-compose -f docker-compose.monitoring.yml up -d

# Access monitoring
# Prometheus: http://localhost:9090
# Grafana: http://localhost:3001
```

## 📚 Additional Resources

### Documentation
- [API Documentation](http://localhost:8000/docs)
- [Database Schema](database/schema.sql)
- [Configuration Reference](env.example)

### Support
- GitHub Issues: [Repository Issues]
- Documentation: [Project Wiki]
- Community: [Discord/Slack Channel]

### Training Materials
- [User Guide](docs/USER_GUIDE.md)
- [Developer Guide](docs/DEVELOPER_GUIDE.md)
- [API Reference](docs/API_REFERENCE.md)

---

**Need Help?** Check the troubleshooting section or open an issue on GitHub.
