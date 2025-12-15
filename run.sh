#!/bin/bash

# Universal Website Scraper - Run Script
# This script sets up and starts the web scraper server

set -e

echo "Setting up Universal Website Scraper..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Install Playwright browsers
echo "Installing Playwright browsers..."
playwright install chromium

echo "Starting server on http://localhost:8000..."
echo "Press Ctrl+C to stop the server"

# Start the server
cd app
python main.py
