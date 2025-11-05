import logging
import asyncio
import threading
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import json
import time
import numpy as np
from collections import defaultdict

from fastapi import FastAPI, Request, Response, BackgroundTasks
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
import chromadb
from langchain_anthropic import ChatAnthropic
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder

from config import config
from tools import PrometheusClient, RunbookExecutorClient, ApprovalClient

# Configure logging
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI
app = FastAPI(title="AI SRE Agent")

# Prometheus metrics
ALERTS_RECEIVED = Counter('agent_alerts_received_total', 'Alerts received', ['severity', 'alertname'])
RUNBOOK_EXECUTIONS = Counter('agent_runbook_executions_total', 'Runbook executions', ['runbook_id', 'status'])
RESOLUTION_TIME = Histogram('agent_resolution_time_seconds', 'Time to resolve incidents')
APPROVAL_REQUESTS = Counter('agent_approval_requests_total', 'Approval requests', ['status'])
CONFIDENCE_SCORE = Gauge('agent_confidence_score', 'Agent confidence score', ['runbook_id'])
PROACTIVE_RECOMMENDATIONS = Counter('agent_proactive_recommendations_total', 'Proactive recommendations', ['type'])

# Initialize clients
prometheus_client = PrometheusClient(config.PROMETHEUS_URL)
runbook_client = RunbookExecutorClient(config.RUNBOOK_EXECUTOR_URL)
approval_client = ApprovalClient(config.APPROVAL_UI_URL)

# Initialize ChromaDB
chroma_client = chromadb.HttpClient(host=config.CHROMADB_HOST.replace('http://', '').split(':')[0], 
                                     port=int(config.CHROMADB_HOST.split(':')[-1]))

# Collections
incidents_collection = None
runbook_scores_collection = None
root_causes_collection = None
recommendations_collection = None

def initialize_collections():
    """Initialize ChromaDB collections"""
    global incidents_collection, runbook_scores_collection, root_causes_collection, recommendations_collection
    
    try:
        incidents_collection = chroma_client.get_or_create_collection(
            name=config.INCIDENTS_COLLECTION
        )
        
        runbook_scores_collection = chroma_client.get_or_create_collection(
            name=config.RUNBOOK_SCORES_COLLECTION
        )
        
        root_causes_collection = chroma_client.get_or_create_collection(
            name=config.ROOT_CAUSES_COLLECTION
        )
        
        recommendations_collection = chroma_client.get_or_create_collection(
            name=config.PROACTIVE_RECOMMENDATIONS_COLLECTION
        )
        
        logger.info("ChromaDB collections initialized successfully")
    except Exception as e:
        logger.error(f"Error initializing ChromaDB collections: {e}")
        import traceback
        logger.error(traceback.format_exc())

# Initialize LLM
llm = None

def initialize_llm():
    """Initialize Claude LLM"""
    global llm
    try:
        llm = ChatAnthropic(
            model="claude-3-5-sonnet-20241022",
            anthropic_api_key=config.ANTHROPIC_API_KEY,
            temperature=0.1,
            max_tokens=4096
        )
        logger.info("Claude LLM initialized successfully")
    except Exception as e:
        logger.error(f"Error initializing LLM: {e}")
        raise

class IncidentContext:
    """Context for an incident being handled"""
    def __init__(self, alert_data: Dict[str, Any]):
        self.alert_data = alert_data
        self.start_time = datetime.utcnow()
        self.incident_id = f"incident_{int(time.time() * 1000)}"
        self.runbooks_executed = []
        self.metrics_snapshot = {}
        self.similar_incidents = []
        self.confidence_scores = {}
        self.explanations = []
        self.root_cause = None
        self.resolution_successful = False

def calculate_confidence_score(runbook_id: str, alert_name: str, context_similarity: float) -> float:
    """Calculate confidence score for a runbook based on historical data"""
    try:
        # Query historical data for this runbook-alert pair
        results = incidents_collection.query(
            query_texts=[f"{alert_name} {runbook_id}"],
            n_results=20
        )
        
        if not results['ids'][0]:
            # No historical data, return moderate confidence
            return 0.5
        
        # Calculate success rate
        successes = 0
        total = 0
        recency_scores = []
        
        for i, metadata in enumerate(results['metadatas'][0]):
            if metadata.get('runbook_id') == runbook_id and metadata.get('alert_name') == alert_name:
                total += 1
                if metadata.get('success', False):
                    successes += 1
                
                # Calculate recency weight (exponential decay)
                incident_time = datetime.fromisoformat(metadata.get('timestamp', datetime.utcnow().isoformat()))
                days_ago = (datetime.utcnow() - incident_time).days
                recency_score = np.exp(-days_ago / 30)  # 30-day half-life
                recency_scores.append(recency_score)
        
        if total == 0:
            return 0.5
        
        # Calculate weighted confidence
        success_rate = successes / total
        avg_recency = sum(recency_scores) / len(recency_scores) if recency_scores else 0.5
        
        # Combine factors
        confidence = (
            config.SUCCESS_WEIGHT * success_rate +
            config.RECENCY_WEIGHT * avg_recency +
            config.CONTEXT_WEIGHT * context_similarity
        )
        
        return min(max(confidence, 0.0), 1.0)  # Clamp to [0, 1]
    
    except Exception as e:
        logger.error(f"Error calculating confidence score: {e}")
        return 0.5

def find_similar_incidents(alert_name: str, description: str, n_results: int = 5) -> List[Dict[str, Any]]:
    """Find similar past incidents using vector search"""
    try:
        query_text = f"{alert_name}: {description}"
        results = incidents_collection.query(
            query_texts=[query_text],
            n_results=n_results
        )
        
        similar_incidents = []
        for i, incident_id in enumerate(results['ids'][0]):
            metadata = results['metadatas'][0][i]
            distance = results['distances'][0][i] if 'distances' in results else None
            
            similar_incidents.append({
                'incident_id': incident_id,
                'alert_name': metadata.get('alert_name'),
                'runbook_used': metadata.get('runbook_id'),
                'success': metadata.get('success'),
                'resolution_time': metadata.get('resolution_time'),
                'timestamp': metadata.get('timestamp'),
                'similarity': 1 - distance if distance else None
            })
        
        return similar_incidents
    
    except Exception as e:
        logger.error(f"Error finding similar incidents: {e}")
        return []

def store_incident(context: IncidentContext, runbook_id: str, success: bool, output: str):
    """Store incident data in vector database"""
    try:
        alert_name = context.alert_data.get('alerts', [{}])[0].get('labels', {}).get('alertname', 'unknown')
        description = context.alert_data.get('alerts', [{}])[0].get('annotations', {}).get('description', '')
        
        resolution_time = (datetime.utcnow() - context.start_time).total_seconds()
        
        document = f"{alert_name}: {description} | Runbook: {runbook_id} | Success: {success}"
        
        metadata = {
            'incident_id': context.incident_id,
            'alert_name': alert_name,
            'runbook_id': runbook_id,
            'success': success,
            'resolution_time': resolution_time,
            'timestamp': context.start_time.isoformat(),
            'metrics_snapshot': json.dumps(context.metrics_snapshot),
            'output': output[:500]  # Truncate for storage
        }
        
        incidents_collection.add(
            documents=[document],
            metadatas=[metadata],
            ids=[context.incident_id]
        )
        
        logger.info(f"Stored incident {context.incident_id} in vector database")
        
    except Exception as e:
        logger.error(f"Error storing incident: {e}")

async def analyze_root_cause(context: IncidentContext, llm: ChatAnthropic) -> str:
    """Generate root cause analysis using AI"""
    try:
        alert_info = context.alert_data.get('alerts', [{}])[0]
        alert_name = alert_info.get('labels', {}).get('alertname', 'unknown')
        description = alert_info.get('annotations', {}).get('description', '')
        
        # Get metric trends
        metrics_analysis = []
        for metric_name, metric_value in context.metrics_snapshot.items():
            trend = prometheus_client.analyze_trend(metric_name, duration_seconds=3600)
            metrics_analysis.append(f"{metric_name}: {trend}")
        
        # Build context for LLM
        prompt = f"""Analyze the root cause of this incident:

Alert: {alert_name}
Description: {description}

Metrics Snapshot:
{json.dumps(context.metrics_snapshot, indent=2)}

Metric Trends (past hour):
{json.dumps(metrics_analysis, indent=2)}

Similar Past Incidents:
{json.dumps(context.similar_incidents, indent=2)}

Runbooks Executed:
{json.dumps(context.runbooks_executed, indent=2)}

Based on this information, provide:
1. Most likely root cause
2. Contributing factors
3. Why this happened
4. Recommendations to prevent recurrence

Be concise and specific."""

        response = await llm.ainvoke(prompt)
        root_cause_analysis = response.content
        
        # Store in vector DB
        root_causes_collection.add(
            documents=[root_cause_analysis],
            metadatas=[{
                'incident_id': context.incident_id,
                'alert_name': alert_name,
                'timestamp': datetime.utcnow().isoformat()
            }],
            ids=[f"rca_{context.incident_id}"]
        )
        
        context.root_cause = root_cause_analysis
        logger.info(f"Root cause analysis completed for {context.incident_id}")
        
        return root_cause_analysis
    
    except Exception as e:
        logger.error(f"Error analyzing root cause: {e}")
        return "Unable to determine root cause"

async def generate_explanation(
    context: IncidentContext,
    runbook_id: str,
    confidence: float,
    alternatives: List[Dict[str, Any]],
    llm: ChatAnthropic
) -> str:
    """Generate natural language explanation for runbook selection"""
    try:
        prompt = f"""Explain why this runbook was selected:

Selected Runbook: {runbook_id}
Confidence Score: {confidence:.2f}

Alert Context:
{json.dumps(context.alert_data.get('alerts', [{}])[0], indent=2)}

Similar Past Incidents (top 3):
{json.dumps(context.similar_incidents[:3], indent=2)}

Alternative Runbooks Considered:
{json.dumps(alternatives, indent=2)}

Generate a clear, concise explanation (2-3 sentences) of why this runbook was chosen.
Include:
- Why it's appropriate for this specific incident
- Historical success rate if available
- Why it was chosen over alternatives"""

        response = await llm.ainvoke(prompt)
        explanation = response.content
        
        context.explanations.append({
            'runbook_id': runbook_id,
            'explanation': explanation,
            'confidence': confidence
        })
        
        return explanation
    
    except Exception as e:
        logger.error(f"Error generating explanation: {e}")
        return f"Selected {runbook_id} based on confidence score of {confidence:.2f}"

async def multi_step_resolution(context: IncidentContext, llm: ChatAnthropic) -> Dict[str, Any]:
    """Execute multi-step resolution with conditional logic"""
    try:
        alert_info = context.alert_data.get('alerts', [{}])[0]
        alert_name = alert_info.get('labels', {}).get('alertname', 'unknown')
        
        # Get available runbooks
        available_runbooks = runbook_client.list_runbooks()
        
        # Start with diagnostic runbooks
        step_count = 0
        max_steps = 5
        resolution_plan = []
        
        while step_count < max_steps:
            step_count += 1
            
            # Check if issue is resolved
            current_metric = prometheus_client.get_metric_value(f'up{{job="sample-app"}}')
            if current_metric == 1.0:
                # Check if error rate is normal
                error_rate = prometheus_client.get_metric_value(
                    'rate(http_requests_total{status=~"5.."}[1m])'
                )
                if error_rate is not None and error_rate < 0.01:
                    logger.info("Issue appears to be resolved")
                    context.resolution_successful = True
                    break
            
            # Decide next action using LLM
            prompt = f"""You are an SRE agent handling this incident:

Alert: {alert_name}
Current Step: {step_count}

Actions taken so far:
{json.dumps(resolution_plan, indent=2)}

Available runbooks:
{json.dumps([{'id': r['id'], 'name': r['name'], 'risk_level': r['risk_level'], 'category': r['category']} for r in available_runbooks], indent=2)}

Current metrics:
{json.dumps(context.metrics_snapshot, indent=2)}

Decide the next best action. Respond with JSON:
{{
    "runbook_id": "id of runbook to execute",
    "parameters": {{}},
    "reasoning": "why this action",
    "stop": false or true if issue is resolved or escalation needed
}}"""

            response = await llm.ainvoke(prompt)
            
            try:
                # Parse LLM response
                decision = json.loads(response.content)
                
                if decision.get('stop', False):
                    logger.info(f"Multi-step resolution stopping: {decision.get('reasoning')}")
                    break
                
                runbook_id = decision.get('runbook_id')
                parameters = decision.get('parameters', {})
                reasoning = decision.get('reasoning', '')
                
                # Execute runbook
                logger.info(f"Step {step_count}: Executing {runbook_id}")
                result = runbook_client.execute(runbook_id, parameters)
                
                resolution_plan.append({
                    'step': step_count,
                    'runbook': runbook_id,
                    'reasoning': reasoning,
                    'success': result.get('success', False),
                    'output': result.get('output', '')[:200]
                })
                
                context.runbooks_executed.append({
                    'runbook_id': runbook_id,
                    'step': step_count,
                    'success': result.get('success', False)
                })
                
                # Wait a bit for metrics to update
                await asyncio.sleep(10)
                
            except json.JSONDecodeError:
                logger.error("Failed to parse LLM decision")
                break
        
        return {
            'steps_taken': step_count,
            'resolution_plan': resolution_plan,
            'success': context.resolution_successful
        }
    
    except Exception as e:
        logger.error(f"Error in multi-step resolution: {e}")
        return {'steps_taken': 0, 'success': False, 'error': str(e)}

async def handle_alert(alert_data: Dict[str, Any]):
    """Main alert handling logic with all AI capabilities"""
    context = IncidentContext(alert_data)
    
    try:
        alerts = alert_data.get('alerts', [])
        if not alerts:
            logger.warning("Received alert webhook with no alerts")
            return
        
        for alert in alerts:
            labels = alert.get('labels', {})
            annotations = alert.get('annotations', {})
            
            alert_name = labels.get('alertname', 'unknown')
            severity = labels.get('severity', 'unknown')
            description = annotations.get('description', '')
            
            logger.info(f"Handling alert: {alert_name} (severity: {severity})")
            
            # Record metric
            ALERTS_RECEIVED.labels(severity=severity, alertname=alert_name).inc()
            
            # Capture metrics snapshot
            context.metrics_snapshot = {
                'error_rate': prometheus_client.get_metric_value('rate(http_requests_total{status=~"5.."}[1m])'),
                'response_time_p95': prometheus_client.get_metric_value(
                    'histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[1m]))'
                ),
                'memory_usage': prometheus_client.get_metric_value('process_resident_memory_bytes / 1024 / 1024'),
                'cpu_usage': prometheus_client.get_metric_value('rate(process_cpu_seconds_total[1m])')
            }
            
            # Find similar past incidents
            context.similar_incidents = find_similar_incidents(alert_name, description)
            logger.info(f"Found {len(context.similar_incidents)} similar incidents")
            
            # Get runbook hints from alert
            runbook_hints = annotations.get('runbook_hint', '').split(',')
            runbook_hints = [hint.strip() for hint in runbook_hints if hint.strip()]
            
            # Get available runbooks
            available_runbooks = runbook_client.list_runbooks()
            
            # Calculate confidence scores for relevant runbooks
            runbook_candidates = []
            for runbook in available_runbooks:
                runbook_id = runbook['id']
                
                # Check if runbook matches hints
                if runbook_hints and not any(hint in runbook_id for hint in runbook_hints):
                    continue
                
                # Calculate confidence
                context_similarity = 0.8 if context.similar_incidents else 0.5
                confidence = calculate_confidence_score(runbook_id, alert_name, context_similarity)
                
                runbook_candidates.append({
                    'runbook_id': runbook_id,
                    'confidence': confidence,
                    'risk_level': runbook['risk_level'],
                    'requires_approval': runbook['requires_approval'],
                    'name': runbook['name']
                })
                
                CONFIDENCE_SCORE.labels(runbook_id=runbook_id).set(confidence)
            
            # Sort by confidence
            runbook_candidates.sort(key=lambda x: x['confidence'], reverse=True)
            
            if not runbook_candidates:
                logger.warning(f"No suitable runbooks found for {alert_name}")
                continue
            
            # Select best runbook
            best_runbook = runbook_candidates[0]
            runbook_id = best_runbook['runbook_id']
            confidence = best_runbook['confidence']
            
            logger.info(f"Selected runbook: {runbook_id} (confidence: {confidence:.2f})")
            
            # Generate explanation
            explanation = await generate_explanation(
                context, runbook_id, confidence,
                runbook_candidates[1:4], llm
            )
            logger.info(f"Explanation: {explanation}")
            
            # Determine if approval needed
            needs_approval = (
                best_runbook['requires_approval'] or
                best_runbook['risk_level'] == 'high' or
                confidence < config.CONFIDENCE_THRESHOLD
            )
            
            if needs_approval:
                logger.info(f"Requesting approval for {runbook_id}")
                APPROVAL_REQUESTS.labels(status='requested').inc()
                
                approval_request_id = approval_client.request_approval({
                    'incident_id': context.incident_id,
                    'alert_name': alert_name,
                    'runbook_id': runbook_id,
                    'confidence': confidence,
                    'explanation': explanation,
                    'risk_level': best_runbook['risk_level'],
                    'similar_incidents': context.similar_incidents[:3],
                    'metrics': context.metrics_snapshot
                })
                
                # In a real system, would wait for approval
                # For PoC, we'll simulate approval after a delay
                logger.info(f"Approval requested: {approval_request_id}")
                # Simulated approval for PoC
                approved = True
            else:
                approved = True
            
            if approved:
                # Execute multi-step resolution
                logger.info("Starting multi-step resolution")
                resolution_result = await multi_step_resolution(context, llm)
                
                logger.info(f"Resolution completed: {resolution_result}")
                
                # Store incident
                store_incident(
                    context,
                    runbook_id,
                    resolution_result['success'],
                    json.dumps(resolution_result)
                )
                
                # Perform root cause analysis
                logger.info("Performing root cause analysis")
                root_cause = await analyze_root_cause(context, llm)
                logger.info(f"Root cause: {root_cause}")
                
                # Record resolution time
                resolution_time = (datetime.utcnow() - context.start_time).total_seconds()
                RESOLUTION_TIME.observe(resolution_time)
                
                logger.info(f"Incident {context.incident_id} handled in {resolution_time:.2f}s")
            else:
                logger.info("Approval denied or timed out")
                APPROVAL_REQUESTS.labels(status='denied').inc()
    
    except Exception as e:
        logger.error(f"Error handling alert: {e}", exc_info=True)

async def proactive_monitoring():
    """Background job for proactive monitoring and recommendations"""
    logger.info("Starting proactive monitoring")
    
    while True:
        try:
            await asyncio.sleep(config.PROACTIVE_CHECK_INTERVAL)
            
            logger.debug("Running proactive analysis")
            
            # Analyze key metrics for trends
            metrics_to_monitor = {
                'memory_usage': 'process_resident_memory_bytes{job="sample-app"} / 1024 / 1024',
                'error_rate': 'rate(http_requests_total{job="sample-app",status=~"5.."}[5m])',
                'response_time': 'histogram_quantile(0.95, rate(http_request_duration_seconds_bucket{job="sample-app"}[5m]))'
            }
            
            recommendations = []
            
            for metric_name, query in metrics_to_monitor.items():
                trend = prometheus_client.analyze_trend(query, duration_seconds=config.TREND_ANALYSIS_WINDOW)
                
                if trend['trend'] == 'increasing' and trend['change_percent'] > 30:
                    # Generate recommendation
                    prompt = f"""Based on this metric trend, provide a proactive recommendation:

Metric: {metric_name}
Trend: {trend['trend']}
Change: {trend['change_percent']:.1f}%
Current Value: {trend['current_value']}

Provide a brief recommendation to prevent potential issues."""

                    response = await llm.ainvoke(prompt)
                    recommendation_text = response.content
                    
                    recommendation = {
                        'metric': metric_name,
                        'trend': trend,
                        'recommendation': recommendation_text,
                        'timestamp': datetime.utcnow().isoformat(),
                        'priority': 'high' if trend['change_percent'] > 50 else 'medium'
                    }
                    
                    recommendations.append(recommendation)
                    
                    # Store in vector DB
                    recommendations_collection.add(
                        documents=[recommendation_text],
                        metadatas=[{
                            'metric': metric_name,
                            'trend': trend['trend'],
                            'change_percent': trend['change_percent'],
                            'timestamp': datetime.utcnow().isoformat()
                        }],
                        ids=[f"rec_{int(time.time() * 1000)}"]
                    )
                    
                    # Send to approval UI
                    approval_client.send_proactive_recommendation(recommendation)
                    
                    PROACTIVE_RECOMMENDATIONS.labels(type=metric_name).inc()
                    
                    logger.info(f"Generated proactive recommendation for {metric_name}")
            
        except Exception as e:
            logger.error(f"Error in proactive monitoring: {e}")

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    try:
        config.validate()
        initialize_collections()
        initialize_llm()
        
        # Start proactive monitoring in background
        asyncio.create_task(proactive_monitoring())
        
        logger.info("AI Agent started successfully")
    except Exception as e:
        logger.error(f"Startup error: {e}")
        raise

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "AI SRE Agent is running",
        "model": "claude-3-5-sonnet-20241022",
        "capabilities": [
            "Alert response",
            "Runbook execution",
            "Learning from history",
            "Root cause analysis",
            "Proactive recommendations",
            "Multi-step resolution"
        ]
    }

@app.get("/health")
async def health():
    """Health check"""
    return {"status": "healthy", "llm_initialized": llm is not None}

@app.get("/metrics")
async def metrics():
    """Prometheus metrics"""
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.post("/webhook/alerts")
async def alert_webhook(request: Request, background_tasks: BackgroundTasks):
    """Webhook endpoint for Alertmanager"""
    try:
        alert_data = await request.json()
        logger.info(f"Received alert webhook: {json.dumps(alert_data, indent=2)[:500]}")
        
        # Handle alert in background
        background_tasks.add_task(handle_alert, alert_data)
        
        return {"status": "accepted"}
    except Exception as e:
        logger.error(f"Error processing alert webhook: {e}")
        return {"status": "error", "error": str(e)}

@app.post("/webhook/notifications")
async def notification_webhook(request: Request):
    """Webhook for general notifications"""
    try:
        data = await request.json()
        logger.info(f"Received notification: {json.dumps(data, indent=2)[:500]}")
        return {"status": "accepted"}
    except Exception as e:
        logger.error(f"Error processing notification: {e}")
        return {"status": "error", "error": str(e)}

@app.get("/incidents")
async def list_incidents():
    """List recent incidents"""
    try:
        # Query recent incidents
        results = incidents_collection.get(limit=20)
        
        incidents = []
        for i, incident_id in enumerate(results['ids']):
            metadata = results['metadatas'][i]
            incidents.append({
                'incident_id': incident_id,
                'alert_name': metadata.get('alert_name'),
                'runbook_id': metadata.get('runbook_id'),
                'success': metadata.get('success'),
                'resolution_time': metadata.get('resolution_time'),
                'timestamp': metadata.get('timestamp')
            })
        
        return {'incidents': incidents, 'count': len(incidents)}
    except Exception as e:
        logger.error(f"Error listing incidents: {e}")
        return {'incidents': [], 'error': str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=config.PORT)

