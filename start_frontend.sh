#!/bin/bash

# Start Frontend Server
echo "Starting Frontend Server..."
cd frontend

# Install dependencies if needed
if [ ! -d "node_modules" ]; then
    echo "Installing dependencies..."
    npm install
fi

# Start server
echo "Starting React app on http://localhost:3000"
npm start






