import os
from typing import Optional

class Config:
    """Configuration for AI Agent"""
    
    # API Keys
    ANTHROPIC_API_KEY: str = os.getenv('ANTHROPIC_API_KEY', '')
    
    # Service URLs
    PROMETHEUS_URL: str = os.getenv('PROMETHEUS_URL', 'http://prometheus:9090')
    CHROMADB_HOST: str = os.getenv('CHROMADB_HOST', 'http://chromadb:8000')
    RUNBOOK_EXECUTOR_URL: str = os.getenv('RUNBOOK_EXECUTOR_URL', 'http://runbook-executor:8001')
    APPROVAL_UI_URL: str = os.getenv('APPROVAL_UI_URL', 'http://approval-ui:8501')
    
    # Agent Configuration
    PORT: int = int(os.getenv('PORT', '8002'))
    LOG_LEVEL: str = os.getenv('LOG_LEVEL', 'INFO')
    
    # Learning Configuration
    CONFIDENCE_THRESHOLD: float = float(os.getenv('CONFIDENCE_THRESHOLD', '0.7'))
    SIMILARITY_THRESHOLD: float = 0.75
    RECENCY_WEIGHT: float = 0.3
    SUCCESS_WEIGHT: float = 0.5
    CONTEXT_WEIGHT: float = 0.2
    
    # Proactive Monitoring
    PROACTIVE_CHECK_INTERVAL: int = 300  # 5 minutes
    TREND_ANALYSIS_WINDOW: int = 3600  # 1 hour
    
    # ChromaDB Collections
    INCIDENTS_COLLECTION: str = 'incidents'
    RUNBOOK_SCORES_COLLECTION: str = 'runbook_scores'
    ROOT_CAUSES_COLLECTION: str = 'root_causes'
    PROACTIVE_RECOMMENDATIONS_COLLECTION: str = 'proactive_recommendations'
    
    @classmethod
    def validate(cls):
        """Validate configuration"""
        if not cls.ANTHROPIC_API_KEY:
            raise ValueError("ANTHROPIC_API_KEY environment variable is required")
        return True

config = Config()

