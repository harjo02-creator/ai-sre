import streamlit as st
import time
import json
from datetime import datetime
from typing import Dict, List, Any
from collections import defaultdict
import threading
from fastapi import FastAPI
import uvicorn

# In-memory storage (in production, use Redis or database)
approval_requests = {}
proactive_recommendations = []
request_lock = threading.Lock()

# FastAPI app for receiving requests
api = FastAPI()

@api.post("/api/approval/request")
async def create_approval_request(request_data: dict):
    """Receive approval request from agent"""
    request_id = f"req_{int(time.time() * 1000)}"
    
    with request_lock:
        approval_requests[request_id] = {
            'id': request_id,
            'status': 'pending',
            'created_at': datetime.utcnow().isoformat(),
            **request_data
        }
    
    return {'request_id': request_id, 'status': 'pending'}

@api.get("/api/approval/status/{request_id}")
async def get_approval_status(request_id: str):
    """Get approval request status"""
    with request_lock:
        request = approval_requests.get(request_id)
    
    if not request:
        return {'status': 'not_found'}
    
    return request

@api.post("/api/recommendations")
async def create_recommendation(recommendation: dict):
    """Receive proactive recommendation"""
    recommendation['id'] = f"rec_{int(time.time() * 1000)}"
    recommendation['created_at'] = datetime.utcnow().isoformat()
    
    with request_lock:
        proactive_recommendations.append(recommendation)
    
    return {'status': 'received', 'id': recommendation['id']}

# Start FastAPI server in background thread
def start_api_server():
    uvicorn.run(api, host="0.0.0.0", port=8501, log_level="warning")

# Start API server
threading.Thread(target=start_api_server, daemon=True).start()

# Streamlit UI
st.set_page_config(
    page_title="AI SRE - Approval Interface",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 AI SRE Agent - Human Approval Interface")

# Sidebar for navigation
page = st.sidebar.radio(
    "Navigation",
    ["Pending Approvals", "Proactive Recommendations", "Approval History", "System Status"]
)

if page == "Pending Approvals":
    st.header("Pending Approval Requests")
    
    # Get pending requests
    with request_lock:
        pending = {k: v for k, v in approval_requests.items() if v['status'] == 'pending'}
    
    if not pending:
        st.info("No pending approval requests")
    else:
        for request_id, request in pending.items():
            with st.expander(f"🔔 {request.get('alert_name', 'Unknown Alert')} - {request.get('runbook_id', 'Unknown Runbook')}", expanded=True):
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.subheader("Alert Details")
                    st.write(f"**Incident ID:** {request.get('incident_id', 'N/A')}")
                    st.write(f"**Alert:** {request.get('alert_name', 'N/A')}")
                    st.write(f"**Proposed Runbook:** `{request.get('runbook_id', 'N/A')}`")
                    st.write(f"**Risk Level:** {request.get('risk_level', 'unknown').upper()}")
                    st.write(f"**Confidence Score:** {request.get('confidence', 0):.2%}")
                    st.write(f"**Requested:** {request.get('created_at', 'N/A')}")
                    
                    st.markdown("---")
                    st.subheader("AI Explanation")
                    st.info(request.get('explanation', 'No explanation provided'))
                    
                    st.markdown("---")
                    st.subheader("Current Metrics")
                    metrics = request.get('metrics', {})
                    if metrics:
                        metric_cols = st.columns(len(metrics))
                        for i, (metric, value) in enumerate(metrics.items()):
                            with metric_cols[i]:
                                st.metric(metric.replace('_', ' ').title(), f"{value:.2f}" if value else "N/A")
                    
                    st.markdown("---")
                    st.subheader("Similar Past Incidents")
                    similar = request.get('similar_incidents', [])
                    if similar:
                        for incident in similar[:3]:
                            success_icon = "✅" if incident.get('success') else "❌"
                            st.write(f"{success_icon} {incident.get('alert_name')} - {incident.get('runbook_used')} ({incident.get('resolution_time', 0):.1f}s)")
                    else:
                        st.write("No similar incidents found")
                
                with col2:
                    st.subheader("Decision")
                    
                    # Decision buttons
                    if st.button("✅ Approve", key=f"approve_{request_id}", type="primary"):
                        with request_lock:
                            approval_requests[request_id]['status'] = 'approved'
                            approval_requests[request_id]['approved_at'] = datetime.utcnow().isoformat()
                        st.success("Approved! Agent will proceed with execution.")
                        st.rerun()
                    
                    if st.button("❌ Reject", key=f"reject_{request_id}", type="secondary"):
                        with request_lock:
                            approval_requests[request_id]['status'] = 'rejected'
                            approval_requests[request_id]['rejected_at'] = datetime.utcnow().isoformat()
                        st.warning("Rejected. Agent will not execute this runbook.")
                        st.rerun()
                    
                    if st.button("ℹ️ Request More Info", key=f"info_{request_id}"):
                        with request_lock:
                            approval_requests[request_id]['status'] = 'info_requested'
                        st.info("Info requested from agent")
                        st.rerun()
                    
                    st.markdown("---")
                    st.subheader("Manual Override")
                    
                    # Allow specifying different runbook
                    alt_runbook = st.text_input("Alternative Runbook ID", key=f"alt_{request_id}")
                    if st.button("Execute Alternative", key=f"alt_exec_{request_id}"):
                        if alt_runbook:
                            with request_lock:
                                approval_requests[request_id]['status'] = 'alternative'
                                approval_requests[request_id]['alternative_runbook'] = alt_runbook
                            st.success(f"Will execute {alt_runbook} instead")
                            st.rerun()

elif page == "Proactive Recommendations":
    st.header("Proactive Recommendations")
    
    with request_lock:
        recs = proactive_recommendations.copy()
    
    if not recs:
        st.info("No proactive recommendations yet")
    else:
        # Filter controls
        col1, col2 = st.columns([1, 3])
        with col1:
            priority_filter = st.selectbox("Filter by Priority", ["All", "high", "medium", "low"])
        
        # Display recommendations
        for rec in reversed(recs):  # Most recent first
            if priority_filter != "All" and rec.get('priority', 'medium') != priority_filter:
                continue
            
            priority = rec.get('priority', 'medium')
            priority_color = {
                'high': '🔴',
                'medium': '🟡',
                'low': '🟢'
            }.get(priority, '⚪')
            
            with st.expander(f"{priority_color} {rec.get('metric', 'Unknown Metric')} - {rec.get('timestamp', 'N/A')[:19]}", expanded=False):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.write(f"**Metric:** {rec.get('metric', 'N/A')}")
                    
                    trend = rec.get('trend', {})
                    if trend:
                        st.write(f"**Trend:** {trend.get('trend', 'unknown').upper()}")
                        st.write(f"**Change:** {trend.get('change_percent', 0):.1f}%")
                        st.write(f"**Current Value:** {trend.get('current_value', 0):.2f}")
                    
                    st.markdown("---")
                    st.write("**Recommendation:**")
                    st.info(rec.get('recommendation', 'No recommendation'))
                
                with col2:
                    if st.button("✅ Acknowledge", key=f"ack_{rec.get('id')}"):
                        st.success("Acknowledged")
                    
                    if st.button("🚀 Take Action", key=f"action_{rec.get('id')}"):
                        st.info("Action initiated")
                    
                    if st.button("🗑️ Dismiss", key=f"dismiss_{rec.get('id')}"):
                        with request_lock:
                            proactive_recommendations.remove(rec)
                        st.rerun()

elif page == "Approval History":
    st.header("Approval History")
    
    with request_lock:
        all_requests = approval_requests.copy()
    
    # Filter by status
    status_filter = st.selectbox("Filter by Status", ["All", "approved", "rejected", "pending", "info_requested"])
    
    # Statistics
    col1, col2, col3, col4 = st.columns(4)
    
    total = len(all_requests)
    approved = sum(1 for r in all_requests.values() if r['status'] == 'approved')
    rejected = sum(1 for r in all_requests.values() if r['status'] == 'rejected')
    pending = sum(1 for r in all_requests.values() if r['status'] == 'pending')
    
    with col1:
        st.metric("Total Requests", total)
    with col2:
        st.metric("Approved", approved, f"{(approved/total*100 if total > 0 else 0):.1f}%")
    with col3:
        st.metric("Rejected", rejected, f"{(rejected/total*100 if total > 0 else 0):.1f}%")
    with col4:
        st.metric("Pending", pending)
    
    st.markdown("---")
    
    # Display history
    filtered_requests = {
        k: v for k, v in all_requests.items()
        if status_filter == "All" or v['status'] == status_filter
    }
    
    if not filtered_requests:
        st.info("No requests found")
    else:
        for request_id, request in sorted(filtered_requests.items(), key=lambda x: x[1].get('created_at', ''), reverse=True):
            status = request['status']
            status_icon = {
                'approved': '✅',
                'rejected': '❌',
                'pending': '⏳',
                'info_requested': 'ℹ️'
            }.get(status, '❓')
            
            with st.expander(f"{status_icon} {request.get('alert_name', 'Unknown')} - {request.get('runbook_id', 'Unknown')}", expanded=False):
                st.write(f"**Status:** {status.upper()}")
                st.write(f"**Incident ID:** {request.get('incident_id', 'N/A')}")
                st.write(f"**Runbook:** {request.get('runbook_id', 'N/A')}")
                st.write(f"**Confidence:** {request.get('confidence', 0):.2%}")
                st.write(f"**Created:** {request.get('created_at', 'N/A')}")
                
                if status == 'approved':
                    st.write(f"**Approved At:** {request.get('approved_at', 'N/A')}")
                elif status == 'rejected':
                    st.write(f"**Rejected At:** {request.get('rejected_at', 'N/A')}")

elif page == "System Status":
    st.header("System Status")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Service Health")
        
        # Mock service health checks
        services = {
            "AI Agent": "✅ Healthy",
            "Runbook Executor": "✅ Healthy",
            "Prometheus": "✅ Healthy",
            "Grafana": "✅ Healthy",
            "ChromaDB": "✅ Healthy",
            "Sample App": "✅ Healthy"
        }
        
        for service, status in services.items():
            st.write(f"**{service}:** {status}")
    
    with col2:
        st.subheader("Statistics")
        
        with request_lock:
            total_approvals = len(approval_requests)
            total_recs = len(proactive_recommendations)
        
        st.metric("Total Approval Requests", total_approvals)
        st.metric("Proactive Recommendations", total_recs)
        st.metric("Uptime", "99.9%")
    
    st.markdown("---")
    
    st.subheader("Quick Links")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("[Prometheus](http://localhost:9090)")
    with col2:
        st.markdown("[Grafana](http://localhost:3000)")
    with col3:
        st.markdown("[Alertmanager](http://localhost:9093)")

# Auto-refresh
st.sidebar.markdown("---")
if st.sidebar.checkbox("Auto-refresh (5s)", value=False):
    time.sleep(5)
    st.rerun()

# Footer
st.sidebar.markdown("---")
st.sidebar.info("AI SRE Agent v1.0\nPowered by Claude")

