#!/bin/bash
echo "Starting Trading Platform services..."
docker-compose up -d
echo "Waiting for database to initialize..."
sleep 5
source venv/bin/activate
# Start fastapi in background
python start_backend.py &
# Start streamlit
streamlit run app.py
