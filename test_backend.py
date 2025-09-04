#!/usr/bin/env python3
"""
Simple test script to verify backend dependencies are working
"""

import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

try:
    print("Testing backend dependencies...")
    
    # Test FastAPI
    from fastapi import FastAPI
    print("✅ FastAPI imported successfully")
    
    # Test OpenAI
    import openai
    print("✅ OpenAI imported successfully")
    
    # Test other dependencies
    import uvicorn
    print("✅ Uvicorn imported successfully")
    
    import pydantic
    print("✅ Pydantic imported successfully")
    
    import httpx
    print("✅ HTTPx imported successfully")
    
    print("\n🎉 All core dependencies are working!")
    print("\nNext steps:")
    print("1. Install Node.js from https://nodejs.org/")
    print("2. Install Docker Desktop from https://www.docker.com/products/docker-desktop/")
    print("3. Install PostgreSQL from https://www.postgresql.org/download/windows/")
    print("4. Add your OpenAI API key to the .env file")
    print("5. Run: docker-compose up -d")
    
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Please install missing dependencies with: pip install <package>")
except Exception as e:
    print(f"❌ Error: {e}")
