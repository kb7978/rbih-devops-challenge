# RBIH DevOps Challenge

## Overview

This project implements two Python-based microservices deployed on a local Kubernetes cluster.

### Services

### payment-gateway

The payment gateway accepts incoming payment requests and forwards them to the payment-processor service.

Endpoints:

- POST `/payment`
- GET `/health`
- GET `/metrics`

---

### payment-processor

The payment processor receives payment requests from the gateway, processes them, and returns a response.

Endpoints:

- POST `/process`
- GET `/health`
- GET `/metrics`

---

# Project Structure

```
rbih-devops-challenge/
├── payment-gateway/
│   ├── app.py
│   ├── Dockerfile
│   └── requirements.txt
│
├── payment-processor/
│   ├── app.py
│   ├── Dockerfile
│   └── requirements.txt
│
├── k8s/
│   ├── namespace.yaml
│   ├── configmap.yaml
│   ├── gateway-deployment.yaml
│   ├── gateway-service.yaml
│   ├── processor-deployment.yaml
│   └── processor-service.yaml
│
├── .gitignore
└── README.md
```

---

# Architecture

                    
                           Client     
                    
                              |
                              |
                     NodePort Service
                              |
                              v
                  
                      payment-gateway     
                        (2 Replicas)      
               
                              |
                     ClusterIP Service
                              |
                              v
               
                     payment-processor      
                       (2 Replicas)        
              



# Local Kubernetes Environment

A local Kubernetes cluster was created using **Multipass**.

Cluster Configuration

- 1 Control Plane Node
- 2 Worker Nodes
- Kubernetes v1.34.9
- Container Runtime: containerd
- CNI Plugin: Weave Net

The application was deployed and tested successfully on this three-node Kubernetes cluster.

---

# Technologies Used

- Python 3.12
- Flask
- Docker
- Kubernetes
- containerd
- Multipass
- Prometheus Metrics

---

# Prerequisites

- Ubuntu 22.04 / 24.04
- Docker
- Kubernetes
- kubectl
- Multipass
- containerd

---

# Build Docker Images

### Build payment-processor


cd payment-processor
docker build -t payment-processor:1.0.0 .


### Build payment-gateway


cd payment-gateway
docker build -t payment-gateway:1.0.0 .


---

# Image Distribution

Since the Kubernetes nodes did not have Internet connectivity, Docker images could not be pulled from Docker Hub.

The following approach was used.

### Export Docker Images


docker save -o payment-gateway.tar payment-gateway:1.0.0

docker save -o payment-processor.tar payment-processor:1.0.0


### Transfer Images to Kubernetes Nodes

Images were copied to the Kubernetes virtual machines using Multipass.

Example:


multipass transfer payment-gateway.tar master-node:/home/ubuntu/

multipass transfer payment-processor.tar master-node:/home/ubuntu/


The same process was repeated for both worker nodes.

### Import Images into containerd


sudo ctr -n k8s.io images import payment-gateway.tar

sudo ctr -n k8s.io images import payment-processor.tar


Since images already existed locally on every Kubernetes node, the Deployments use:


imagePullPolicy: Never
```

---

# Deploy Kubernetes Resources

Deploy Namespace


kubectl apply -f k8s/namespace.yaml


Deploy ConfigMap


kubectl apply -f k8s/configmap.yaml


Deploy Remaining Resources


kubectl apply -f k8s/



# Verify Deployment

Check Pods


kubectl get pods -n rbih-devops


Check Deployments


kubectl get deployments -n rbih-devops


Check Services


kubectl get svc -n rbih-devops


---

# Test the Application

Example Request


curl -X POST http://<NODE-IP>:<NODEPORT>/payment \
-H "Content-Type: application/json" \
-d '{
  "amount":100,
  "currency":"INR",
  "customer":"Test User"
}'


Expected Response

```json
{
  "status": "SUCCESS",
  "transactionId": "TXN123456",
  "payment": {
    "amount": 100,
    "currency": "INR",
    "customer": "Test User"
  }
}


---

# Production Readiness

The following production-ready practices were implemented.

- Kubernetes Deployments
- ConfigMap for configuration management
- ClusterIP Service for internal communication
- NodePort Service for external access
- Readiness Probe
- Liveness Probe
- Resource Requests
- Resource Limits
- High Availability using two replicas
- Prometheus-compatible Metrics endpoint
- Health Check endpoints
- Environment variable based service configuration

---

# Challenges Encountered

During implementation, the Kubernetes nodes did not have Internet access.

To deploy the application successfully:

- Docker images were built on the host machine.
- Images were exported using `docker save`.
- Images were transferred to each Kubernetes node using `multipass transfer`.
- Images were imported into the `containerd` runtime using `ctr`.
- Deployments were configured with `imagePullPolicy: Never` to use locally available images.

---

# Future Improvements

- Ingress Controller
- Horizontal Pod Autoscaler (HPA)
- Jenkins CI/CD Pipeline
- Helm Chart
- Prometheus & Grafana Monitoring
- SigNoz Observability
- TLS/HTTPS using Ingress
- Docker Hub or private container registry integration
