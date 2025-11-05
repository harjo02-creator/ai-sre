# Deployment Guide

This guide covers deployment considerations for the AI SRE system beyond the local Docker Compose setup.

## 🚨 Important Notice

**This is a Proof of Concept.** Before deploying to any environment handling real workloads:

1. Complete security hardening
2. Implement authentication/authorization
3. Add high availability
4. Set up proper monitoring
5. Conduct security audit
6. Implement backup/recovery
7. Load test thoroughly

---

## Local Development Deployment

### Quick Start

```bash
# Standard deployment
make setup

# Development with hot reload
cp docker-compose.override.yml.example docker-compose.override.yml
docker-compose up -d
```

### Resource Requirements

- **CPU**: 2+ cores
- **RAM**: 4GB minimum, 8GB recommended
- **Disk**: 10GB minimum
- **Network**: Outbound HTTPS (for API calls)

---

## Docker Compose Production

### Prerequisites

1. **Secrets Management**
```bash
# Don't use .env in production!
# Use Docker secrets or environment injection

# Example with Docker secrets:
echo "your-api-key" | docker secret create anthropic_api_key -
```

2. **Persistent Volumes**
```yaml
# In docker-compose.yml
volumes:
  chromadb-data:
    driver: local
    driver_opts:
      type: none
      device: /mnt/data/chromadb
      o: bind
```

3. **Resource Limits**
```yaml
services:
  ai-agent:
    deploy:
      resources:
        limits:
          cpus: '1.0'
          memory: 1G
        reservations:
          cpus: '0.5'
          memory: 512M
```

4. **Health Checks**
```yaml
services:
  ai-agent:
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8002/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
```

### Production docker-compose.yml

```yaml
version: '3.8'

services:
  ai-agent:
    build:
      context: ./agent
      target: production  # Multi-stage build
    restart: unless-stopped
    environment:
      - ANTHROPIC_API_KEY_FILE=/run/secrets/anthropic_api_key
    secrets:
      - anthropic_api_key
    deploy:
      resources:
        limits:
          cpus: '1.0'
          memory: 1G
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8002/health"]
      interval: 30s
      timeout: 10s
      retries: 3
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"
    networks:
      - ai-sre-internal
      - ai-sre-external

secrets:
  anthropic_api_key:
    external: true

networks:
  ai-sre-internal:
    internal: true
  ai-sre-external:
```

---

## Kubernetes Deployment

### Architecture

```
┌─────────────────────────────────────────┐
│         Ingress Controller              │
│  (Traefik / Nginx / Istio)             │
└──────────────┬──────────────────────────┘
               │
       ┌───────┴────────┐
       │                │
   ┌───▼───┐      ┌────▼────┐
   │Grafana│      │Approval │
   │       │      │   UI    │
   └───┬───┘      └────┬────┘
       │               │
   ┌───▼───────────────▼────┐
   │    AI Agent Service    │
   │  (Deployment: 2 pods)  │
   └───┬───────────┬────────┘
       │           │
   ┌───▼───┐   ┌──▼──────┐
   │Prom   │   │ChromaDB │
   │ etheus│   │StatefulS│
   └───┬───┘   └─────────┘
       │
   ┌───▼────────┐
   │ Runbook    │
   │ Executor   │
   └────────────┘
```

### Namespace Setup

```yaml
# namespace.yaml
apiVersion: v1
kind: Namespace
metadata:
  name: ai-sre
  labels:
    name: ai-sre
    monitoring: enabled
```

### ConfigMaps

```yaml
# configmap.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: prometheus-config
  namespace: ai-sre
data:
  prometheus.yml: |
    # Your prometheus config here
```

### Secrets

```yaml
# secret.yaml
apiVersion: v1
kind: Secret
metadata:
  name: ai-sre-secrets
  namespace: ai-sre
type: Opaque
data:
  anthropic-api-key: <base64-encoded-key>
```

### StatefulSet for ChromaDB

```yaml
# chromadb-statefulset.yaml
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: chromadb
  namespace: ai-sre
spec:
  serviceName: chromadb
  replicas: 1
  selector:
    matchLabels:
      app: chromadb
  template:
    metadata:
      labels:
        app: chromadb
    spec:
      containers:
      - name: chromadb
        image: chromadb/chroma:latest
        ports:
        - containerPort: 8000
          name: http
        volumeMounts:
        - name: data
          mountPath: /chroma/chroma
        resources:
          requests:
            memory: "512Mi"
            cpu: "250m"
          limits:
            memory: "1Gi"
            cpu: "500m"
  volumeClaimTemplates:
  - metadata:
      name: data
    spec:
      accessModes: ["ReadWriteOnce"]
      storageClassName: "fast-ssd"
      resources:
        requests:
          storage: 10Gi
```

### Deployment for AI Agent

```yaml
# ai-agent-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ai-agent
  namespace: ai-sre
spec:
  replicas: 2
  selector:
    matchLabels:
      app: ai-agent
  template:
    metadata:
      labels:
        app: ai-agent
      annotations:
        prometheus.io/scrape: "true"
        prometheus.io/port: "8002"
        prometheus.io/path: "/metrics"
    spec:
      serviceAccountName: ai-agent
      containers:
      - name: ai-agent
        image: your-registry/ai-agent:1.0.0
        ports:
        - containerPort: 8002
          name: http
        env:
        - name: ANTHROPIC_API_KEY
          valueFrom:
            secretKeyRef:
              name: ai-sre-secrets
              key: anthropic-api-key
        - name: PROMETHEUS_URL
          value: "http://prometheus:9090"
        - name: CHROMADB_HOST
          value: "http://chromadb:8000"
        resources:
          requests:
            memory: "512Mi"
            cpu: "500m"
          limits:
            memory: "1Gi"
            cpu: "1000m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8002
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8002
          initialDelaySeconds: 10
          periodSeconds: 5
```

### RBAC

```yaml
# rbac.yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: ai-agent
  namespace: ai-sre

---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: ai-agent-role
  namespace: ai-sre
rules:
- apiGroups: ["apps"]
  resources: ["deployments", "statefulsets"]
  verbs: ["get", "list", "patch"]
- apiGroups: [""]
  resources: ["pods"]
  verbs: ["get", "list", "delete"]

---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: ai-agent-rolebinding
  namespace: ai-sre
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: Role
  name: ai-agent-role
subjects:
- kind: ServiceAccount
  name: ai-agent
  namespace: ai-sre
```

### Ingress

```yaml
# ingress.yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: ai-sre-ingress
  namespace: ai-sre
  annotations:
    cert-manager.io/cluster-issuer: "letsencrypt-prod"
    nginx.ingress.kubernetes.io/force-ssl-redirect: "true"
spec:
  tls:
  - hosts:
    - ai-sre.example.com
    secretName: ai-sre-tls
  rules:
  - host: ai-sre.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: approval-ui
            port:
              number: 8501
      - path: /grafana
        pathType: Prefix
        backend:
          service:
            name: grafana
            port:
              number: 3000
```

### Deploy to Kubernetes

```bash
# Create namespace
kubectl apply -f kubernetes/namespace.yaml

# Apply secrets (create them first!)
kubectl apply -f kubernetes/secrets.yaml

# Apply ConfigMaps
kubectl apply -f kubernetes/configmaps.yaml

# Deploy services
kubectl apply -f kubernetes/

# Check status
kubectl get pods -n ai-sre
kubectl get svc -n ai-sre

# View logs
kubectl logs -f -n ai-sre deployment/ai-agent
```

---

## Cloud Deployments

### AWS

#### Using ECS Fargate

```bash
# 1. Push images to ECR
aws ecr create-repository --repository-name ai-sre/ai-agent

docker build -t ai-agent ./agent
docker tag ai-agent:latest ${AWS_ACCOUNT}.dkr.ecr.us-east-1.amazonaws.com/ai-sre/ai-agent:latest
docker push ${AWS_ACCOUNT}.dkr.ecr.us-east-1.amazonaws.com/ai-sre/ai-agent:latest

# 2. Create ECS cluster
aws ecs create-cluster --cluster-name ai-sre-cluster

# 3. Create task definition
aws ecs register-task-definition --cli-input-json file://ecs-task-def.json

# 4. Create service
aws ecs create-service --cluster ai-sre-cluster --service-name ai-agent --task-definition ai-agent:1 --desired-count 2
```

#### Using EKS

```bash
# Create cluster
eksctl create cluster --name ai-sre --region us-east-1 --nodegroup-name standard-workers --node-type t3.medium --nodes 3

# Deploy
kubectl apply -f kubernetes/

# Set up load balancer
kubectl apply -f https://raw.githubusercontent.com/kubernetes/ingress-nginx/controller-v1.8.1/deploy/static/provider/aws/deploy.yaml
```

### GCP

#### Using Cloud Run

```bash
# Build and push
gcloud builds submit --tag gcr.io/${PROJECT_ID}/ai-agent ./agent

# Deploy
gcloud run deploy ai-agent \
  --image gcr.io/${PROJECT_ID}/ai-agent \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars ANTHROPIC_API_KEY=${API_KEY}
```

#### Using GKE

```bash
# Create cluster
gcloud container clusters create ai-sre-cluster --num-nodes=3 --zone=us-central1-a

# Get credentials
gcloud container clusters get-credentials ai-sre-cluster --zone=us-central1-a

# Deploy
kubectl apply -f kubernetes/
```

### Azure

#### Using ACI

```bash
# Create resource group
az group create --name ai-sre-rg --location eastus

# Create container instance
az container create \
  --resource-group ai-sre-rg \
  --name ai-agent \
  --image your-registry.azurecr.io/ai-agent:latest \
  --cpu 1 \
  --memory 1 \
  --environment-variables ANTHROPIC_API_KEY=${API_KEY}
```

#### Using AKS

```bash
# Create cluster
az aks create --resource-group ai-sre-rg --name ai-sre-cluster --node-count 3 --enable-addons monitoring

# Get credentials
az aks get-credentials --resource-group ai-sre-rg --name ai-sre-cluster

# Deploy
kubectl apply -f kubernetes/
```

---

## Security Hardening

### 1. Network Security

```yaml
# network-policy.yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: ai-agent-netpol
  namespace: ai-sre
spec:
  podSelector:
    matchLabels:
      app: ai-agent
  policyTypes:
  - Ingress
  - Egress
  ingress:
  - from:
    - namespaceSelector:
        matchLabels:
          name: ai-sre
    ports:
    - protocol: TCP
      port: 8002
  egress:
  - to:
    - namespaceSelector: {}
    ports:
    - protocol: TCP
      port: 443  # HTTPS for API calls
```

### 2. Pod Security

```yaml
# pod-security.yaml
apiVersion: v1
kind: Pod
metadata:
  name: ai-agent
spec:
  securityContext:
    runAsNonRoot: true
    runAsUser: 1000
    fsGroup: 1000
    seccompProfile:
      type: RuntimeDefault
  containers:
  - name: ai-agent
    securityContext:
      allowPrivilegeEscalation: false
      readOnlyRootFilesystem: true
      capabilities:
        drop:
        - ALL
```

### 3. Secrets Encryption

```bash
# Enable encryption at rest (K8s)
kubectl create secret generic encryption-config --from-file=encryption-config.yaml

# Use external secrets operator
kubectl apply -f https://raw.githubusercontent.com/external-secrets/external-secrets/main/deploy/crds/bundle.yaml
```

---

## Monitoring Production

### Prometheus ServiceMonitor

```yaml
# servicemonitor.yaml
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  name: ai-agent
  namespace: ai-sre
spec:
  selector:
    matchLabels:
      app: ai-agent
  endpoints:
  - port: http
    path: /metrics
    interval: 30s
```

### Grafana Setup

```bash
# Install Grafana via Helm
helm repo add grafana https://grafana.github.io/helm-charts
helm install grafana grafana/grafana \
  --namespace ai-sre \
  --set persistence.enabled=true \
  --set persistence.size=10Gi
```

### Logging

```yaml
# fluentd-daemonset.yaml
apiVersion: apps/v1
kind: DaemonSet
metadata:
  name: fluentd
  namespace: ai-sre
spec:
  selector:
    matchLabels:
      app: fluentd
  template:
    metadata:
      labels:
        app: fluentd
    spec:
      containers:
      - name: fluentd
        image: fluent/fluentd-kubernetes-daemonset:v1-debian-elasticsearch
        env:
        - name: FLUENT_ELASTICSEARCH_HOST
          value: "elasticsearch.logging"
```

---

## Backup & Recovery

### ChromaDB Backup

```bash
# Kubernetes CronJob for backups
apiVersion: batch/v1
kind: CronJob
metadata:
  name: chromadb-backup
  namespace: ai-sre
spec:
  schedule: "0 2 * * *"  # Daily at 2 AM
  jobTemplate:
    spec:
      template:
        spec:
          containers:
          - name: backup
            image: appropriate/curl
            command:
            - /bin/sh
            - -c
            - |
              kubectl exec chromadb-0 -- tar czf /tmp/backup.tar.gz /chroma/chroma
              kubectl cp ai-sre/chromadb-0:/tmp/backup.tar.gz ./backup-$(date +%Y%m%d).tar.gz
              # Upload to S3/GCS/Azure Blob
          restartPolicy: OnFailure
```

### Disaster Recovery

1. **Regular backups** of ChromaDB data
2. **Configuration as code** (store in Git)
3. **Automated restoration** procedures
4. **Regular DR drills**

---

## Scaling

### Horizontal Pod Autoscaler

```yaml
# hpa.yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: ai-agent-hpa
  namespace: ai-sre
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: ai-agent
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
```

### Load Balancing

Use service mesh for advanced load balancing:

```bash
# Install Istio
istioctl install --set profile=default

# Enable sidecar injection
kubectl label namespace ai-sre istio-injection=enabled

# Deploy with Istio
kubectl apply -f kubernetes/
```

---

## Cost Optimization

1. **Right-size resources** based on actual usage
2. **Use spot/preemptible instances** for non-critical workloads
3. **Implement request timeouts** to prevent API cost runaway
4. **Cache frequently accessed data**
5. **Monitor API costs** via Anthropic dashboard

---

## Checklist for Production

- [ ] Security audit completed
- [ ] Secrets properly managed
- [ ] Authentication/authorization implemented
- [ ] TLS/HTTPS everywhere
- [ ] Network policies configured
- [ ] Resource limits set
- [ ] Health checks configured
- [ ] Logging centralized
- [ ] Monitoring and alerting set up
- [ ] Backup/recovery tested
- [ ] Disaster recovery plan documented
- [ ] Load testing completed
- [ ] Performance tuning done
- [ ] Cost optimization implemented
- [ ] Documentation updated
- [ ] Team trained
- [ ] Incident response plan ready
- [ ] Compliance requirements met

---

**Remember: This PoC needs significant hardening before production use!**

