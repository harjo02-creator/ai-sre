import time
import threading
import random
import psutil
from fastapi import FastAPI, Response
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
import uvicorn

app = FastAPI(title="Sample App for AI SRE PoC")

# Prometheus metrics
REQUEST_COUNT = Counter('http_requests_total', 'Total HTTP requests', ['method', 'endpoint', 'status'])
REQUEST_DURATION = Histogram('http_request_duration_seconds', 'HTTP request duration', ['endpoint'])
MEMORY_USAGE = Gauge('app_memory_usage_bytes', 'Application memory usage in bytes')
CPU_USAGE = Gauge('app_cpu_usage_percent', 'Application CPU usage percentage')

# Issue simulation state
issue_state = {
    'high_cpu': False,
    'memory_leak': False,
    'slow_response': False,
    'errors': False,
    'memory_leak_size': 0
}

memory_leak_data = []

def cpu_burn():
    """Simulate high CPU usage"""
    end_time = time.time() + 60  # Burn CPU for 60 seconds
    while time.time() < end_time and issue_state['high_cpu']:
        _ = sum(i * i for i in range(10000))
        time.sleep(0.001)
    issue_state['high_cpu'] = False

def update_metrics():
    """Background thread to update system metrics"""
    process = psutil.Process()
    while True:
        try:
            MEMORY_USAGE.set(process.memory_info().rss)
            CPU_USAGE.set(process.cpu_times().user + process.cpu_times().system)
        except:
            pass
        time.sleep(5)

# Start metrics updater
threading.Thread(target=update_metrics, daemon=True).start()

@app.get("/")
async def root():
    """Root endpoint"""
    start_time = time.time()
    
    # Simulate slow response if triggered
    if issue_state['slow_response']:
        time.sleep(random.uniform(2, 5))
    
    # Simulate errors if triggered
    if issue_state['errors']:
        REQUEST_COUNT.labels(method='GET', endpoint='/', status='500').inc()
        REQUEST_DURATION.labels(endpoint='/').observe(time.time() - start_time)
        return Response(status_code=500, content="Simulated error")
    
    REQUEST_COUNT.labels(method='GET', endpoint='/', status='200').inc()
    REQUEST_DURATION.labels(endpoint='/').observe(time.time() - start_time)
    
    return {
        "message": "Sample App is running",
        "active_issues": [k for k, v in issue_state.items() if v]
    }

@app.get("/health")
async def health():
    """Health check endpoint"""
    REQUEST_COUNT.labels(method='GET', endpoint='/health', status='200').inc()
    return {"status": "healthy"}

@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint"""
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.post("/trigger/high-cpu")
async def trigger_high_cpu():
    """Trigger high CPU usage"""
    if not issue_state['high_cpu']:
        issue_state['high_cpu'] = True
        threading.Thread(target=cpu_burn, daemon=True).start()
        return {"message": "High CPU usage triggered", "duration": "60 seconds"}
    return {"message": "High CPU already active"}

@app.post("/trigger/memory-leak")
async def trigger_memory_leak():
    """Trigger memory leak"""
    global memory_leak_data
    issue_state['memory_leak'] = True
    # Allocate ~50MB
    memory_leak_data.append(bytearray(50 * 1024 * 1024))
    issue_state['memory_leak_size'] += 50
    return {
        "message": "Memory leak triggered", 
        "total_leaked_mb": issue_state['memory_leak_size']
    }

@app.post("/trigger/slow-response")
async def trigger_slow_response():
    """Trigger slow response times"""
    issue_state['slow_response'] = True
    return {"message": "Slow response triggered", "duration": "until reset"}

@app.post("/trigger/errors")
async def trigger_errors():
    """Trigger 500 errors"""
    issue_state['errors'] = True
    return {"message": "Error mode triggered", "duration": "until reset"}

@app.post("/reset")
async def reset_issues():
    """Reset all simulated issues"""
    global memory_leak_data
    issue_state['high_cpu'] = False
    issue_state['memory_leak'] = False
    issue_state['slow_response'] = False
    issue_state['errors'] = False
    issue_state['memory_leak_size'] = 0
    memory_leak_data = []
    return {"message": "All issues reset"}

@app.get("/status")
async def status():
    """Get current status of all issues"""
    return {
        "issues": issue_state,
        "memory_mb": psutil.Process().memory_info().rss / 1024 / 1024
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8080)

