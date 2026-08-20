# Security runbook

Never commit `.env`, API keys, passwords, tokens, or cloud service-account files. Use environment variables locally and a secret manager or GitHub Secrets in CI/CD. The sample Compose credentials are development-only. Production deployments should apply least privilege to object storage, Kafka, warehouse, Redis, and orchestration accounts; restrict customer PII to approved roles; encrypt data in transit and at rest; and rotate credentials.
