# Kubernetes Production Deployment

This directory contains production deployment manifests for Veritas Intelligence.

## Apply the manifest

```bash
kubectl apply -f k8s/production-deployment.yaml
```

## What is included

- Namespace: `veritas-intelligence`
- Secrets and ConfigMap for production configuration
- Stateful Postgres deployment with PVC
- Redis deployment
- Backend FastAPI deployment
- Edge gateway deployment
- Mock local SLM deployment
- Frontend deployment
- Ingress manifest for `veritas.example.com`

## Notes

- Replace placeholders in the Secret block with actual credentials before applying.
- Build and push runtime images for `veritas-backend`, `veritas-gateway`, `veritas-mock-vllm`, and `veritas-frontend`.
- Ensure an ingress controller is installed before applying the `Ingress` resource.
