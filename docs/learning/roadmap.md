# AWS roadmap: from zero to running FILTHY CASUAL on AWS

Each lesson adds a real piece of the store and gets its own notes in `lessons/`.
Graduation = rebuild everything from my notes, without help.

| # | Lesson | What it adds to the store | Status |
|---|---|---|---|
| 0 | Account and safety | MFA, zero-spend budget, CLI with short-lived credentials | ✅ |
| 1 | IAM | Least-privilege roles, STS | ✅ |
| 2 | S3 | Private, encrypted storage; presigned URLs; bucket policies | ✅ |
| 3 | CloudFront | Storefront served worldwide over HTTPS from a private bucket | ✅ |
| 4 | Route 53 + ACM | Own domain and TLS certificate | waiting on a domain |
| 5 | VPC | Networking: subnets, route tables, security groups | ✅ |
| 6 | EC2 | Virtual servers, and when not to use them | ✅ |
| 7 | RDS | Postgres for the Django API | ✅ |
| 8 | Docker + ECR | The API as a container image | ✅ |
| 9 | ECS Fargate | Run the API without managing servers | ✅ |
| 10 | Secrets Manager | Stripe and Django secrets out of code | |
| 11 | CloudWatch | Logs, metrics, alarms | |
| 12 | Infrastructure as Code | Everything above rebuilt from code | |
| 13 | CI/CD | GitHub Actions deploys with OIDC, no stored keys | |
| 14 | Lambda | Serverless jobs: order emails, image resizing | |
| 15 | Kubernetes | The API on Kubernetes: locally with kind (free), then a same-day EKS lab (control plane ~$0.10/hour) | |
| 16 | Graduation | Tear down, rebuild from notes alone (Kubernetes included) | |

Certifications to pair with it: AWS Solutions Architect – Associate (cloud roles); KCNA (entry-level Kubernetes) right after Lesson 15, CKA later for DevOps/platform roles.
