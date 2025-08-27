#!/usr/bin/env python3
"""
Vercel build script for MyGrowVest Flask application
This script handles the build process and any necessary setup
"""

import os
import sys
import subprocess
from pathlib import Path

def run_command(command):
    """Run a shell command and return the result"""
    try:
        result = subprocess.run(command, shell=True, check=True, 
                              capture_output=True, text=True)
        print(f"✅ {command}")
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"❌ {command} failed: {e.stderr}")
        return None

def main():
    print("🚀 Starting Vercel build process for MyGrowVest...")
    
    # Create necessary directories
    uploads_dir = Path("uploads")
    uploads_dir.mkdir(exist_ok=True)
    print(f"✅ Created uploads directory: {uploads_dir}")
    
    # Install dependencies
    print("📦 Installing Python dependencies...")
    run_command("pip install -r requirements.txt")
    
    # Set environment variables for build
    os.environ.setdefault('FLASK_ENV', 'production')
    
    # Note: Database migrations should be handled separately
    # as Vercel's filesystem is read-only after deployment
    print("⚠️  Note: Database migrations should be run manually after deployment")
    print("   Use: flask db upgrade")
    
    print("✅ Build process completed successfully!")

if __name__ == "__main__":
    main()
