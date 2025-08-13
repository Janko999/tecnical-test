# Kriyadocs DevOps/SysOps Case Study

## Overview
This case study demonstrates a complete DevOps solution using Ansible, Jenkins, Kubernetes, and Rancher for provisioning and deploying a multi-stack web application on AWS.

## Architecture
- **Infrastructure**: AWS VPC with EC2 instances
- **Orchestration**: Kubernetes with Rancher UI
- **Configuration Management**: Ansible
- **CI/CD**: Jenkins Pipeline
- **Monitoring**: Prometheus, Grafana, ELK Stack
- **Applications**: NodeJS, Python, PHP, ElasticSearch, Redis, MongoDB

## Components

### 1. Ansible Infrastructure Provisioning
- VPC and networking setup
- EC2 instance creation and configuration
- Application stack installation

### 2. Jenkins Pipeline
- Multi-stage deployment pipeline
- Application deployment to EC2
- Kubernetes deployment orchestration

### 3. Kubernetes & Rancher
- Helm charts for application deployment
- Rancher UI configuration
- Multi-service orchestration

### 4. Monitoring & Observability
- Prometheus metrics collection
- Grafana dashboards
- ELK stack for logging

## Prerequisites
- AWS CLI configured
- Ansible 2.9+
- Jenkins 2.289+
- kubectl
- helm 3.0+
- Docker

## Quick Start

### 1. Clone the Repository
```bash
git clone <repository-url>
cd devops-case-study
```

### 2. Configure AWS Credentials
```bash
export AWS_ACCESS_KEY_ID=your_access_key
export AWS_SECRET_ACCESS_KEY=your_secret_key
export AWS_DEFAULT_REGION=us-west-2
```

### 3. Run Infrastructure Setup
```bash
cd ansible
ansible-playbook -i inventory.ini playbooks/setup-infrastructure.yml
```

### 4. Deploy Applications
```bash
cd jenkins
./deploy-pipeline.sh
```

### 5. Access Rancher UI
```bash
kubectl port-forward -n cattle-system svc/rancher 8080:80
# Open http://localhost:8080 in browser
```

## Security Considerations
- Separate repositories for different components
- Credentials stored in AWS Secrets Manager
- Network segmentation with VPC
- RBAC implementation in Kubernetes

## Monitoring
- Application health checks
- Container resource monitoring
- Host system metrics
- Custom business metrics

## Troubleshooting
- Check Ansible logs in `ansible/logs/`
- Jenkins pipeline logs in Jenkins UI
- Kubernetes events with `kubectl get events`
- Application logs with `kubectl logs`

## Repository Structure
```
devops-case-study/
├── ansible/           # Infrastructure provisioning
├── jenkins/           # CI/CD pipelines
├── kubernetes/        # K8s manifests and Helm charts
├── monitoring/        # Prometheus, Grafana configs
├── applications/      # Sample applications
└── docs/             # Additional documentation
```
