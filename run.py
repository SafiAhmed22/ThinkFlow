#!/usr/bin/env python3
"""
Think Flow - AI Assistant Web Application
Startup script for easy launching
"""

import os
import sys
import subprocess

def check_dependencies():
    """Check if required packages are installed"""
    required_packages = [
        'flask',
        'google.generativeai',
        'python-pptx',
        'plotly'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ Missing required packages:")
        for package in missing_packages:
            print(f"   - {package}")
        print("\n💡 Install them with: pip install -r requirements.txt")
        return False
    
    return True

def check_api_key():
    """Check if API key is configured"""
    try:
        with open('agents_web.py', 'r') as f:
            content = f.read()
            if 'YOUR_API_KEY_HERE' in content or 'AIzaSyCjtlG93s8KM_o9LNZpUOfIVZm2FWb9YLE' in content:
                print("⚠️  Warning: Please update your Google AI API key in agents_web.py")
                print("   Get your API key from: https://makersuite.google.com/app/apikey")
                return False
    except FileNotFoundError:
        print("❌ agents_web.py not found!")
        return False
    
    return True

def main():
    """Main startup function"""
    print("🚀 Starting Think Flow - AI Assistant")
    print("=" * 50)
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Check API key
    if not check_api_key():
        print("\n⚠️  Continuing without API key validation...")
    
    print("✅ All checks passed!")
    print("\n🌐 Starting web server...")
    print("📱 Open your browser and go to: http://localhost:5000")
    print("🛑 Press Ctrl+C to stop the server")
    print("=" * 50)
    
    # Start the Flask app
    try:
        from app import app
        app.run(debug=True, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        print("\n👋 Shutting down Think Flow...")
    except Exception as e:
        print(f"\n❌ Error starting application: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
