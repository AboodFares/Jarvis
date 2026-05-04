#!/bin/bash
cd /Users/abood/Jarvis
export PATH="/opt/homebrew/bin:$PATH"
venv/bin/python main.py >> /Users/abood/Jarvis/jarvis.log 2>&1
