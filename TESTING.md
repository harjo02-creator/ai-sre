# Testing Guide for AI SRE PoC

This guide provides comprehensive testing scenarios to validate the AI SRE system functionality.

## Prerequisites

Ensure all services are running:
```bash
docker-compose ps
```

All services should show "Up" status.

## Test Scenarios

### Scenario 1: Basic Alert Response

**Objective**: Verify the agent receives and processes alerts

**Steps**:
1. Trigger an error condition:
   ```bash
   curl -X POST http://localhost:8080/trigger/errors
   ```

2. Check Prometheus alerts (should fire within 30 seconds):
   ```bash
   open http://localhost:9090/alerts
   ```

3. Monitor agent logs:
   ```bash
   docker-compose logs -f ai-agent
   ```

4. Expected behavior:
   - Alert fires in Prometheus
   - Alertmanager sends webhook to agent
   - Agent logs show "Handling alert: HighErrorRate"
   - Agent queries metrics
   - Agent searches for similar incidents

5. Reset:
   ```bash
   curl -X POST http://localhost:8080/reset
   ```

**Success Criteria**:
- ✅ Alert visible in Prometheus
- ✅ Agent receives alert webhook
- ✅ Agent processes alert successfully

---

### Scenario 2: Runbook Selection and Execution

**Objective**: Verify agent selects and executes appropriate runbook

**Steps**:
1. Trigger high memory usage:
   ```bash
   curl -X POST http://localhost:8080/trigger/memory-leak
   curl -X POST http://localhost:8080/trigger/memory-leak
   curl -X POST http://localhost:8080/trigger/memory-leak
   ```

2. Wait for HighMemoryUsage alert to fire (~2 minutes)

3. Watch agent logs:
   ```bash
   docker-compose logs -f ai-agent | grep -E "(Selected runbook|confidence|Executing)"
   ```

4. Check runbook executor logs:
   ```bash
   docker-compose logs runbook-executor
   ```

5. Reset:
   ```bash
   curl -X POST http://localhost:8080/reset
   ```

**Success Criteria**:
- ✅ Agent selects appropriate runbook (likely restart_service or check_logs)
- ✅ Confidence score calculated
- ✅ Runbook executor receives request
- ✅ Execution completes (success or failure logged)

---

### Scenario 3: Approval Workflow

**Objective**: Test human-in-the-loop approval process

**Steps**:
1. Open Approval UI:
   ```bash
   open http://localhost:8501
   ```

2. Trigger high-risk scenario:
   ```bash
   curl -X POST http://localhost:8080/trigger/errors
   ```

3. Wait for alert to fire

4. Check "Pending Approvals" tab in UI

5. Expected to see:
   - Alert details
   - Proposed runbook
   - Confidence score
   - AI explanation
   - Similar past incidents
   - Approve/Reject buttons

6. Click "Approve" or "Reject"

7. Verify agent proceeds accordingly

8. Reset:
   ```bash
   curl -X POST http://localhost:8080/reset
   ```

**Success Criteria**:
- ✅ Approval request appears in UI
- ✅ Details are clear and informative
- ✅ Agent waits for approval
- ✅ Approval/rejection is respected

---

### Scenario 4: Learning and Historical Context

**Objective**: Verify agent learns from past incidents

**Steps**:
1. Create multiple incidents of the same type:
   ```bash
   # Incident 1
   curl -X POST http://localhost:8080/trigger/errors
   sleep 120
   curl -X POST http://localhost:8080/reset
   sleep 30
   
   # Incident 2
   curl -X POST http://localhost:8080/trigger/errors
   sleep 120
   curl -X POST http://localhost:8080/reset
   sleep 30
   
   # Incident 3
   curl -X POST http://localhost:8080/trigger/errors
   sleep 120
   ```

2. Check agent logs for "similar incidents":
   ```bash
   docker-compose logs ai-agent | grep "similar incidents"
   ```

3. Verify confidence scores increase over time

4. Query ChromaDB to see stored incidents:
   ```bash
   docker-compose exec ai-agent python -c "
   import chromadb
   client = chromadb.HttpClient(host='chromadb', port=8000)
   collection = client.get_collection('incidents')
   print(f'Total incidents: {collection.count()}')
   "
   ```

5. Reset:
   ```bash
   curl -X POST http://localhost:8080/reset
   ```

**Success Criteria**:
- ✅ Similar incidents found on repeat occurrences
- ✅ Confidence scores referenced in logs
- ✅ Historical data stored in ChromaDB
- ✅ Agent reasoning improves with history

---

### Scenario 5: Multi-Step Resolution

**Objective**: Test complex multi-step incident resolution

**Steps**:
1. Trigger a complex issue:
   ```bash
   curl -X POST http://localhost:8080/trigger/slow-response
   curl -X POST http://localhost:8080/trigger/high-cpu
   ```

2. Monitor agent multi-step execution:
   ```bash
   docker-compose logs -f ai-agent | grep -E "(Step|multi-step|resolution)"
   ```

3. Expected behavior:
   - Agent executes step 1 (likely diagnostic)
   - Checks if resolved
   - If not, executes step 2
   - Continues until resolved or max steps

4. Verify resolution plan in logs

5. Reset:
   ```bash
   curl -X POST http://localhost:8080/reset
   ```

**Success Criteria**:
- ✅ Multiple steps executed
- ✅ Metrics checked between steps
- ✅ Decision made after each step
- ✅ Resolution plan logged

---

### Scenario 6: Root Cause Analysis

**Objective**: Verify agent performs RCA after incident

**Steps**:
1. Trigger incident:
   ```bash
   curl -X POST http://localhost:8080/trigger/memory-leak
   curl -X POST http://localhost:8080/trigger/memory-leak
   ```

2. Wait for alert and resolution

3. Search logs for root cause analysis:
   ```bash
   docker-compose logs ai-agent | grep -A 20 "Root cause"
   ```

4. Expected output:
   - Root cause hypothesis
   - Contributing factors
   - Prevention recommendations

5. Verify RCA stored in ChromaDB:
   ```bash
   docker-compose exec ai-agent python -c "
   import chromadb
   client = chromadb.HttpClient(host='chromadb', port=8000)
   collection = client.get_collection('root_causes')
   print(f'Root cause analyses: {collection.count()}')
   "
   ```

6. Reset:
   ```bash
   curl -X POST http://localhost:8080/reset
   ```

**Success Criteria**:
- ✅ Root cause analysis generated
- ✅ Analysis is relevant and detailed
- ✅ Stored in vector database
- ✅ Includes prevention recommendations

---

### Scenario 7: Proactive Recommendations

**Objective**: Test proactive monitoring and recommendations

**Steps**:
1. Create gradual degradation:
   ```bash
   curl -X POST http://localhost:8080/trigger/memory-leak
   sleep 300  # Wait 5 minutes
   curl -X POST http://localhost:8080/trigger/memory-leak
   sleep 300  # Wait 5 more minutes
   ```

2. Check proactive monitoring logs:
   ```bash
   docker-compose logs ai-agent | grep -i "proactive"
   ```

3. Open Approval UI and check "Proactive Recommendations" tab

4. Expected behavior:
   - Background job detects increasing trend
   - Generates recommendation before alert fires
   - Sends to UI

5. Reset:
   ```bash
   curl -X POST http://localhost:8080/reset
   ```

**Success Criteria**:
- ✅ Trend detected before alert
- ✅ Recommendation generated
- ✅ Visible in approval UI
- ✅ Actionable suggestions provided

---

### Scenario 8: Confidence Score Calculation

**Objective**: Verify confidence scoring mechanism

**Steps**:
1. Clear ChromaDB (fresh start):
   ```bash
   docker-compose restart chromadb ai-agent
   sleep 10
   ```

2. Trigger first incident (no history):
   ```bash
   curl -X POST http://localhost:8080/trigger/errors
   ```

3. Check initial confidence score:
   ```bash
   docker-compose logs ai-agent | grep -i "confidence"
   ```
   - Should be moderate (~0.5) with no history

4. Reset and trigger same type again:
   ```bash
   curl -X POST http://localhost:8080/reset
   sleep 60
   curl -X POST http://localhost:8080/trigger/errors
   ```

5. Check new confidence score
   - Should incorporate historical success

6. Reset:
   ```bash
   curl -X POST http://localhost:8080/reset
   ```

**Success Criteria**:
- ✅ Initial confidence is moderate
- ✅ Confidence adjusts based on history
- ✅ Success rate factored in
- ✅ Recency weight applied

---

### Scenario 9: Dashboard Verification

**Objective**: Verify Grafana dashboards display correctly

**Steps**:
1. Open Grafana:
   ```bash
   open http://localhost:3000
   ```
   - Login: admin / admin

2. Navigate to dashboards

3. Open "System Health - Sample App":
   - Verify request rate graph
   - Check error rate
   - View response time
   - See memory usage

4. Open "AI Agent Activity":
   - Verify alerts received counter
   - Check runbook executions
   - View success rate gauge
   - See resolution time

5. Trigger an incident and watch metrics update in real-time

**Success Criteria**:
- ✅ Dashboards load successfully
- ✅ All panels display data
- ✅ Metrics update in real-time
- ✅ Graphs are meaningful

---

### Scenario 10: Explanation Generation

**Objective**: Test natural language explanation feature

**Steps**:
1. Trigger incident:
   ```bash
   curl -X POST http://localhost:8080/trigger/slow-response
   ```

2. Search logs for explanation:
   ```bash
   docker-compose logs ai-agent | grep -A 5 "Explanation"
   ```

3. Expected content:
   - Why runbook was selected
   - Historical success rate
   - Alternatives considered
   - Clear reasoning

4. Reset:
   ```bash
   curl -X POST http://localhost:8080/reset
   ```

**Success Criteria**:
- ✅ Explanation is generated
- ✅ Reasoning is clear
- ✅ Mentions confidence factors
- ✅ Compares alternatives

---

## Performance Testing

### Load Test: Multiple Alerts

**Objective**: Test agent under load

```bash
# Trigger multiple issues simultaneously
curl -X POST http://localhost:8080/trigger/errors &
curl -X POST http://localhost:8080/trigger/slow-response &
curl -X POST http://localhost:8080/trigger/high-cpu &
curl -X POST http://localhost:8080/trigger/memory-leak &
```

Monitor:
- Agent processing time
- Queue buildup
- Success rate under load

### Stress Test: Continuous Alerts

```bash
# Continuous alert generation
for i in {1..10}; do
  curl -X POST http://localhost:8080/trigger/errors
  sleep 30
  curl -X POST http://localhost:8080/reset
  sleep 30
done
```

Monitor:
- Memory usage of agent
- ChromaDB performance
- Response times

---

## Integration Testing

### End-to-End Flow Test

Complete flow from alert to resolution:

```bash
#!/bin/bash
echo "1. Starting E2E test..."

echo "2. Triggering incident..."
curl -X POST http://localhost:8080/trigger/errors

echo "3. Waiting for alert (30s)..."
sleep 30

echo "4. Checking Prometheus alert..."
curl -s http://localhost:9090/api/v1/alerts | jq '.data.alerts[] | select(.labels.alertname=="HighErrorRate")'

echo "5. Checking agent processed alert..."
docker-compose logs --tail=50 ai-agent | grep "HighErrorRate"

echo "6. Waiting for resolution (60s)..."
sleep 60

echo "7. Verifying incident stored..."
docker-compose exec -T ai-agent python -c "
import chromadb
client = chromadb.HttpClient(host='chromadb', port=8000)
collection = client.get_collection('incidents')
print(f'Total incidents: {collection.count()}')
"

echo "8. Resetting..."
curl -X POST http://localhost:8080/reset

echo "✅ E2E test complete"
```

---

## Troubleshooting Tests

If tests fail, check:

1. **Service Health**
   ```bash
   docker-compose ps
   docker-compose logs [service-name]
   ```

2. **API Connectivity**
   ```bash
   curl http://localhost:8080/health
   curl http://localhost:8002/health
   curl http://localhost:8001/health
   ```

3. **Prometheus Connectivity**
   ```bash
   curl http://localhost:9090/-/healthy
   ```

4. **ChromaDB Connectivity**
   ```bash
   curl http://localhost:8000/api/v1/heartbeat
   ```

5. **Environment Variables**
   ```bash
   docker-compose exec ai-agent env | grep ANTHROPIC
   ```

---

## Test Metrics

Track these metrics during testing:

| Metric | Target | How to Check |
|--------|--------|--------------|
| Alert to Agent Time | < 10s | Prometheus → Agent logs |
| Decision Time | < 30s | Agent logs timestamps |
| Runbook Execution | < 60s | Executor duration |
| Total Resolution Time | < 2min | Start to finish |
| Success Rate | > 80% | Agent metrics |
| Approval Response | < 5min | UI interaction time |

---

## Automated Test Suite

Create `run_tests.sh`:

```bash
#!/bin/bash

echo "🚀 Starting AI SRE Test Suite"

# Test 1: Basic connectivity
echo "Test 1: Service connectivity..."
curl -f http://localhost:8080/health || exit 1
curl -f http://localhost:8002/health || exit 1
curl -f http://localhost:8001/health || exit 1
echo "✅ Connectivity OK"

# Test 2: Alert triggering
echo "Test 2: Alert triggering..."
curl -X POST http://localhost:8080/trigger/errors
sleep 45
docker-compose logs ai-agent | grep -q "HighErrorRate" && echo "✅ Alert received" || echo "❌ Alert not received"
curl -X POST http://localhost:8080/reset

# Test 3: Runbook execution
echo "Test 3: Runbook execution..."
docker-compose logs runbook-executor | grep -q "Executing runbook" && echo "✅ Runbook executed" || echo "⚠️  No execution yet"

# Test 4: Historical storage
echo "Test 4: Historical storage..."
count=$(docker-compose exec -T ai-agent python -c "
import chromadb
client = chromadb.HttpClient(host='chromadb', port=8000)
try:
    collection = client.get_collection('incidents')
    print(collection.count())
except:
    print(0)
" 2>/dev/null)
[ "$count" -gt 0 ] && echo "✅ Incidents stored: $count" || echo "⚠️  No incidents stored yet"

echo "🎉 Test suite complete"
```

Make executable and run:
```bash
chmod +x run_tests.sh
./run_tests.sh
```

---

## Success Checklist

After running all tests, verify:

- [ ] Alerts fire in Prometheus
- [ ] Agent receives alerts via webhook
- [ ] Runbooks are selected with confidence scores
- [ ] Runbooks execute successfully
- [ ] Incidents are stored in ChromaDB
- [ ] Similar incidents are found on repeats
- [ ] Confidence scores adjust over time
- [ ] Multi-step resolution works
- [ ] Root cause analysis is generated
- [ ] Proactive recommendations appear
- [ ] Approval workflow functions
- [ ] Dashboards display correctly
- [ ] Explanations are generated
- [ ] System handles load gracefully

---

## Next Steps

After successful testing:

1. Review agent decision logs
2. Analyze confidence score trends
3. Refine runbooks based on outcomes
4. Add custom alert rules
5. Create domain-specific runbooks
6. Tune confidence threshold
7. Extend with real infrastructure

Happy testing! 🎉

