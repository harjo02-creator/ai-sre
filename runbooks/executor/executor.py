import os
import subprocess
import yaml
import logging
from datetime import datetime
from typing import Dict, List, Optional
from pathlib import Path
from jinja2 import Template
from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from kubernetes import client, config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Runbook Executor")

# Prometheus metrics
EXECUTION_COUNT = Counter('runbook_executions_total', 'Total runbook executions', ['runbook_id', 'status'])
EXECUTION_DURATION = Histogram('runbook_execution_duration_seconds', 'Runbook execution duration', ['runbook_id'])

RUNBOOKS_PATH = os.getenv('RUNBOOKS_PATH', '/app/runbooks')

class ExecutionRequest(BaseModel):
    runbook_id: str
    parameters: Dict[str, str] = {}

class ExecutionResult(BaseModel):
    success: bool
    runbook_id: str
    output: str
    error: Optional[str] = None
    duration: float
    timestamp: str

class Runbook(BaseModel):
    id: str
    name: str
    description: str
    risk_level: str
    requires_approval: bool
    type: str
    category: str
    parameters: List[Dict]
    steps: List[Dict]
    estimated_duration: str
    tags: List[str]

def load_runbook(runbook_id: str) -> Optional[Runbook]:
    """Load a runbook from YAML file"""
    runbook_file = Path(RUNBOOKS_PATH) / f"{runbook_id}.yaml"
    
    if not runbook_file.exists():
        logger.error(f"Runbook file not found: {runbook_file}")
        return None
    
    try:
        with open(runbook_file, 'r') as f:
            data = yaml.safe_load(f)
            return Runbook(**data)
    except Exception as e:
        logger.error(f"Error loading runbook {runbook_id}: {e}")
        return None

def render_template(template_str: str, parameters: Dict[str, str]) -> str:
    """Render Jinja2 template with parameters"""
    template = Template(template_str)
    return template.render(**parameters)

def execute_shell_command(command: str, timeout: int = 30) -> tuple[bool, str, str]:
    """Execute a shell command with timeout"""
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout
        )
        
        success = result.returncode == 0
        stdout = result.stdout
        stderr = result.stderr
        
        return success, stdout, stderr
    except subprocess.TimeoutExpired:
        return False, "", f"Command timed out after {timeout} seconds"
    except Exception as e:
        return False, "", str(e)

def execute_kubernetes_action(step: Dict, parameters: Dict[str, str]) -> tuple[bool, str, str]:
    """Execute Kubernetes action"""
    try:
        # Try to load in-cluster config first, fall back to kubeconfig
        try:
            config.load_incluster_config()
        except:
            config.load_kube_config()
        
        v1 = client.CoreV1Api()
        apps_v1 = client.AppsV1Api()
        
        action = step.get('action')
        resource = step.get('resource')
        namespace = parameters.get('namespace', 'default')
        
        if action == 'scale':
            deployment_name = parameters.get('deployment_name')
            replicas = int(parameters.get('replicas', 3))
            
            # Scale deployment
            body = {'spec': {'replicas': replicas}}
            apps_v1.patch_namespaced_deployment_scale(
                name=deployment_name,
                namespace=namespace,
                body=body
            )
            return True, f"Scaled {deployment_name} to {replicas} replicas", ""
        
        elif action == 'rollout_restart':
            deployment_name = parameters.get('deployment_name')
            
            # Trigger rollout restart by updating annotation
            now = datetime.utcnow().isoformat()
            body = {
                'spec': {
                    'template': {
                        'metadata': {
                            'annotations': {
                                'kubectl.kubernetes.io/restartedAt': now
                            }
                        }
                    }
                }
            }
            apps_v1.patch_namespaced_deployment(
                name=deployment_name,
                namespace=namespace,
                body=body
            )
            return True, f"Triggered rollout restart for {deployment_name}", ""
        
        elif action == 'get_pods':
            deployment_name = parameters.get('deployment_name')
            
            # Get pods for deployment
            label_selector = f"app={deployment_name}"
            pods = v1.list_namespaced_pod(namespace=namespace, label_selector=label_selector)
            
            pod_info = []
            for pod in pods.items:
                pod_info.append(f"{pod.metadata.name}: {pod.status.phase}")
            
            output = "\n".join(pod_info) if pod_info else "No pods found"
            return True, output, ""
        
        else:
            return False, "", f"Unknown Kubernetes action: {action}"
    
    except Exception as e:
        logger.error(f"Kubernetes execution error: {e}")
        return False, "", str(e)

@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "Runbook Executor is running"}

@app.get("/health")
async def health():
    """Health check"""
    return {"status": "healthy"}

@app.get("/metrics")
async def metrics():
    """Prometheus metrics"""
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.get("/runbooks")
async def list_runbooks():
    """List all available runbooks"""
    runbooks = []
    runbooks_dir = Path(RUNBOOKS_PATH)
    
    if not runbooks_dir.exists():
        return {"runbooks": [], "error": "Runbooks directory not found"}
    
    for yaml_file in runbooks_dir.glob("*.yaml"):
        try:
            with open(yaml_file, 'r') as f:
                data = yaml.safe_load(f)
                runbooks.append({
                    "id": data.get('id'),
                    "name": data.get('name'),
                    "description": data.get('description'),
                    "risk_level": data.get('risk_level'),
                    "requires_approval": data.get('requires_approval'),
                    "type": data.get('type'),
                    "category": data.get('category'),
                    "tags": data.get('tags', [])
                })
        except Exception as e:
            logger.error(f"Error reading {yaml_file}: {e}")
    
    return {"runbooks": runbooks, "count": len(runbooks)}

@app.get("/runbooks/{runbook_id}")
async def get_runbook(runbook_id: str):
    """Get details of a specific runbook"""
    runbook = load_runbook(runbook_id)
    
    if not runbook:
        raise HTTPException(status_code=404, detail=f"Runbook {runbook_id} not found")
    
    return runbook

@app.post("/execute")
async def execute_runbook(request: ExecutionRequest) -> ExecutionResult:
    """Execute a runbook"""
    start_time = datetime.utcnow()
    
    # Load runbook
    runbook = load_runbook(request.runbook_id)
    if not runbook:
        raise HTTPException(status_code=404, detail=f"Runbook {request.runbook_id} not found")
    
    logger.info(f"Executing runbook: {runbook.id} with parameters: {request.parameters}")
    
    # Merge default parameters
    parameters = {}
    for param in runbook.parameters:
        param_name = param['name']
        if param_name in request.parameters:
            parameters[param_name] = request.parameters[param_name]
        elif 'default' in param:
            parameters[param_name] = str(param['default'])
        elif param.get('required', False):
            EXECUTION_COUNT.labels(runbook_id=runbook.id, status='failed').inc()
            raise HTTPException(
                status_code=400,
                detail=f"Required parameter '{param_name}' not provided"
            )
    
    # Execute steps
    all_output = []
    all_errors = []
    overall_success = True
    
    for step in runbook.steps:
        step_name = step.get('name', 'unnamed_step')
        logger.info(f"Executing step: {step_name}")
        
        if runbook.type == 'shell':
            # Render command template
            command = render_template(step['action'], parameters)
            timeout = step.get('timeout', 30)
            
            success, stdout, stderr = execute_shell_command(command, timeout)
            
            all_output.append(f"[{step_name}]\n{stdout}")
            if stderr:
                all_errors.append(f"[{step_name}]\n{stderr}")
            
            if not success:
                overall_success = False
                logger.error(f"Step {step_name} failed: {stderr}")
                break
        
        elif runbook.type == 'kubernetes':
            success, output, error = execute_kubernetes_action(step, parameters)
            
            all_output.append(f"[{step_name}]\n{output}")
            if error:
                all_errors.append(f"[{step_name}]\n{error}")
            
            if not success:
                overall_success = False
                logger.error(f"Step {step_name} failed: {error}")
                break
        
        else:
            all_errors.append(f"Unknown runbook type: {runbook.type}")
            overall_success = False
            break
    
    # Calculate duration
    duration = (datetime.utcnow() - start_time).total_seconds()
    
    # Record metrics
    status = 'success' if overall_success else 'failed'
    EXECUTION_COUNT.labels(runbook_id=runbook.id, status=status).inc()
    EXECUTION_DURATION.labels(runbook_id=runbook.id).observe(duration)
    
    result = ExecutionResult(
        success=overall_success,
        runbook_id=runbook.id,
        output="\n".join(all_output),
        error="\n".join(all_errors) if all_errors else None,
        duration=duration,
        timestamp=start_time.isoformat()
    )
    
    logger.info(f"Runbook {runbook.id} execution completed: {status} ({duration:.2f}s)")
    
    return result

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)

