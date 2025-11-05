import httpx
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import json

logger = logging.getLogger(__name__)

class PrometheusClient:
    """Client for querying Prometheus"""
    
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip('/')
        self.client = httpx.Client(timeout=30.0)
    
    def query(self, query: str) -> Dict[str, Any]:
        """Execute a PromQL query"""
        try:
            response = self.client.get(
                f"{self.base_url}/api/v1/query",
                params={"query": query}
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Prometheus query error: {e}")
            return {"status": "error", "error": str(e)}
    
    def query_range(self, query: str, start: datetime, end: datetime, step: str = "15s") -> Dict[str, Any]:
        """Execute a PromQL range query"""
        try:
            response = self.client.get(
                f"{self.base_url}/api/v1/query_range",
                params={
                    "query": query,
                    "start": start.isoformat(),
                    "end": end.isoformat(),
                    "step": step
                }
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Prometheus range query error: {e}")
            return {"status": "error", "error": str(e)}
    
    def get_metric_value(self, query: str) -> Optional[float]:
        """Get current value of a metric"""
        result = self.query(query)
        
        if result.get('status') == 'success':
            data = result.get('data', {})
            results = data.get('result', [])
            if results:
                value = results[0].get('value', [])
                if len(value) > 1:
                    return float(value[1])
        
        return None
    
    def analyze_trend(self, query: str, duration_seconds: int = 3600) -> Dict[str, Any]:
        """Analyze metric trend over time"""
        end = datetime.utcnow()
        start = end - timedelta(seconds=duration_seconds)
        
        result = self.query_range(query, start, end, step="60s")
        
        if result.get('status') != 'success':
            return {"trend": "unknown", "values": []}
        
        data = result.get('data', {})
        results = data.get('result', [])
        
        if not results:
            return {"trend": "no_data", "values": []}
        
        values = results[0].get('values', [])
        if len(values) < 2:
            return {"trend": "insufficient_data", "values": values}
        
        # Calculate trend
        numeric_values = [float(v[1]) for v in values]
        
        # Simple linear trend detection
        first_half_avg = sum(numeric_values[:len(numeric_values)//2]) / (len(numeric_values)//2)
        second_half_avg = sum(numeric_values[len(numeric_values)//2:]) / (len(numeric_values) - len(numeric_values)//2)
        
        change_pct = ((second_half_avg - first_half_avg) / first_half_avg * 100) if first_half_avg > 0 else 0
        
        if change_pct > 20:
            trend = "increasing"
        elif change_pct < -20:
            trend = "decreasing"
        else:
            trend = "stable"
        
        return {
            "trend": trend,
            "change_percent": change_pct,
            "current_value": numeric_values[-1],
            "avg_value": sum(numeric_values) / len(numeric_values),
            "values": values
        }

class RunbookExecutorClient:
    """Client for runbook executor service"""
    
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip('/')
        self.client = httpx.Client(timeout=120.0)
    
    def list_runbooks(self) -> List[Dict[str, Any]]:
        """List all available runbooks"""
        try:
            response = self.client.get(f"{self.base_url}/runbooks")
            response.raise_for_status()
            return response.json().get('runbooks', [])
        except Exception as e:
            logger.error(f"Error listing runbooks: {e}")
            return []
    
    def get_runbook(self, runbook_id: str) -> Optional[Dict[str, Any]]:
        """Get runbook details"""
        try:
            response = self.client.get(f"{self.base_url}/runbooks/{runbook_id}")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Error getting runbook {runbook_id}: {e}")
            return None
    
    def execute(self, runbook_id: str, parameters: Dict[str, str]) -> Dict[str, Any]:
        """Execute a runbook"""
        try:
            response = self.client.post(
                f"{self.base_url}/execute",
                json={"runbook_id": runbook_id, "parameters": parameters}
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Error executing runbook {runbook_id}: {e}")
            return {
                "success": False,
                "error": str(e),
                "runbook_id": runbook_id
            }

class ApprovalClient:
    """Client for approval UI service"""
    
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip('/')
        self.client = httpx.Client(timeout=30.0)
    
    def request_approval(self, request_data: Dict[str, Any]) -> str:
        """Request approval for an action"""
        try:
            response = self.client.post(
                f"{self.base_url}/api/approval/request",
                json=request_data
            )
            response.raise_for_status()
            result = response.json()
            return result.get('request_id', '')
        except Exception as e:
            logger.error(f"Error requesting approval: {e}")
            return ""
    
    def check_approval_status(self, request_id: str) -> Dict[str, Any]:
        """Check status of approval request"""
        try:
            response = self.client.get(
                f"{self.base_url}/api/approval/status/{request_id}"
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Error checking approval status: {e}")
            return {"status": "error", "error": str(e)}
    
    def send_proactive_recommendation(self, recommendation: Dict[str, Any]) -> bool:
        """Send proactive recommendation to UI"""
        try:
            response = self.client.post(
                f"{self.base_url}/api/recommendations",
                json=recommendation
            )
            response.raise_for_status()
            return True
        except Exception as e:
            logger.error(f"Error sending recommendation: {e}")
            return False

