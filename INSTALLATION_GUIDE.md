# 🚀 INGRES Groundwater ChatBOT - Complete Installation Guide

## ✅ **Current Status**
- ✅ **Python 3.13** - Installed and working
- ✅ **Git** - Installed and working  
- ✅ **Backend Dependencies** - Installed and tested
- ✅ **Environment File** - Created (.env)
- ❌ **Node.js** - Needs installation
- ❌ **Docker** - Needs installation
- ❌ **PostgreSQL** - Needs installation

## 🎯 **Installation Steps**

### **Step 1: Install Node.js (Required for Frontend)**

1. **Download Node.js:**
   - Go to: https://nodejs.org/
   - Download: **LTS version** (recommended)
   - Choose: **Windows Installer (.msi)**

2. **Install Node.js:**
   - Run the downloaded `.msi` file
   - Follow the installation wizard
   - ✅ Check "Add to PATH" during installation
   - Restart your terminal after installation

3. **Verify Installation:**
   ```powershell
   node --version
   npm --version
   ```

### **Step 2: Install Docker Desktop (Recommended for Full Deployment)**

1. **Download Docker Desktop:**
   - Go to: https://www.docker.com/products/docker-desktop/
   - Download: **Docker Desktop for Windows**

2. **Install Docker Desktop:**
   - Run the downloaded installer
   - ✅ Enable WSL 2 when prompted
   - Restart your computer after installation

3. **Verify Installation:**
   ```powershell
   docker --version
   docker-compose --version
   ```

### **Step 3: Install PostgreSQL (Database)**

1. **Download PostgreSQL:**
   - Go to: https://www.postgresql.org/download/windows/
   - Download: **PostgreSQL installer**

2. **Install PostgreSQL:**
   - Run the installer
   - Set a password for the `postgres` user (remember this!)
   - ✅ Install pgAdmin (optional, for database management)
   - Note the port (default: 5432)

3. **Verify Installation:**
   ```powershell
   psql --version
   ```

### **Step 4: Configure Your Environment**

1. **Edit the .env file:**
   - Open `.env` in your project root
   - Replace `your-openai-api-key-here` with your actual OpenAI API key
   - Update database credentials if needed

2. **Example .env configuration:**
   ```bash
   OPENAI_API_KEY=sk-your-actual-openai-api-key-here
   DATABASE_URL=postgresql://postgres:your_password@localhost:5432/ingres_groundwater
   ```

## 🚀 **Deployment Options**

### **Option 1: Full Docker Deployment (Recommended)**

After installing Docker:

```powershell
# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

**Access your application:**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

### **Option 2: Local Development**

#### **Start Backend:**
```powershell
cd backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

#### **Start Frontend (after installing Node.js):**
```powershell
cd frontend
npm install
npm run dev
```

## 🔧 **Troubleshooting**

### **Common Issues:**

1. **"node is not recognized":**
   - Restart your terminal after installing Node.js
   - Check if Node.js is in your PATH

2. **"docker is not recognized":**
   - Restart your computer after installing Docker
   - Make sure Docker Desktop is running

3. **Database connection errors:**
   - Make sure PostgreSQL is running
   - Check your database credentials in .env
   - Verify the database exists

4. **Port conflicts:**
   - Change ports in docker-compose.yml if needed
   - Check what's running on ports 3000, 8000, 5432

### **Quick Commands:**

```powershell
# Check what's running on ports
netstat -an | findstr :3000
netstat -an | findstr :8000
netstat -an | findstr :5432

# Stop all Docker containers
docker-compose down

# Rebuild and start
docker-compose up --build -d
```

## 📋 **Installation Checklist**

- [ ] Install Node.js (LTS version)
- [ ] Install Docker Desktop
- [ ] Install PostgreSQL
- [ ] Add OpenAI API key to .env file
- [ ] Test Node.js: `node --version`
- [ ] Test Docker: `docker --version`
- [ ] Test PostgreSQL: `psql --version`
- [ ] Run: `docker-compose up -d`
- [ ] Access: http://localhost:3000

## 🎉 **You're Ready!**

Once all dependencies are installed, your INGRES Groundwater ChatBOT will be ready to run with:

```powershell
docker-compose up -d
```

**Need Help?** Check the troubleshooting section or refer to the main documentation in the `docs/` folder.
