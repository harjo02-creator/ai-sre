#!/bin/bash

# Script to view historical incidents from ChromaDB
# Usage: ./view_incidents.sh [count]

set -e

COUNT=${1:-10}

# Colors
BLUE='\033[0;34m'
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${BLUE}=== Historical Incidents (Last $COUNT) ===${NC}\n"

docker-compose exec -T ai-agent python << EOF
import chromadb
import json
from datetime import datetime

try:
    client = chromadb.HttpClient(host='chromadb', port=8000)
    collection = client.get_collection('incidents')
    
    # Get all incidents
    results = collection.get(limit=$COUNT)
    
    if not results['ids']:
        print("No incidents found yet.")
        exit(0)
    
    print(f"Total incidents in database: {collection.count()}\n")
    print("=" * 80)
    
    # Display each incident
    for i, incident_id in enumerate(results['ids']):
        metadata = results['metadatas'][i]
        document = results['documents'][i]
        
        print(f"\n{i+1}. Incident ID: {incident_id}")
        print(f"   Alert: {metadata.get('alert_name', 'unknown')}")
        print(f"   Runbook: {metadata.get('runbook_id', 'unknown')}")
        print(f"   Status: {'✅ Success' if metadata.get('success') else '❌ Failed'}")
        print(f"   Resolution Time: {metadata.get('resolution_time', 0):.2f}s")
        print(f"   Timestamp: {metadata.get('timestamp', 'unknown')}")
        print(f"   Summary: {document[:100]}...")
        print("-" * 80)
    
except Exception as e:
    print(f"Error: {e}")
    exit(1)
EOF

