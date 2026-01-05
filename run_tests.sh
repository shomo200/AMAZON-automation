#!/bin/bash

# Amazon E2E Test Execution Script

set -e

echo "=========================================="
echo "  Amazon E2E Automation Tests"
echo "=========================================="
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -q -r requirements.txt

# Install Playwright browsers
echo "Checking Playwright browsers..."
playwright install chromium

# Create directories
mkdir -p screenshots traces logs allure-results

# Clean previous results
rm -rf allure-results/*

# Run tests
echo ""
echo "=========================================="
echo "  Running Tests..."
echo "=========================================="
echo ""

pytest tests/test_amazon_e2e.py -v -s --alluredir=allure-results

# Check results
if [ $? -eq 0 ]; then
    echo ""
    echo "✓ All Tests Passed!"
else
    echo ""
    echo "✗ Some Tests Failed"
fi

# Generate Allure report
echo ""
if command -v allure &> /dev/null; then
    allure serve allure-results
else
    echo "Allure not installed. Test results in: allure-results/"
fi

echo ""
echo "Test execution completed!"
