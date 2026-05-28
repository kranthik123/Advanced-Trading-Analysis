#!/bin/bash
echo "Setting up Trading Platform..."
mkdir -p data/timescaledb data/redis logs
if [ ! -f .env ]; then
    cp .env.example .env
    echo "Created .env file. Please edit it with your real credentials."
fi
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
echo "Setup complete! Remember to update your .env file."
