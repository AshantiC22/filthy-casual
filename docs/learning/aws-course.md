# AWS from scratch to pro: the course

**Goal:** run FILTHY CASUAL on AWS the way a professional team would, and come out with the skills cloud and DevOps jobs ask for. Every lesson builds a real piece of the store, so the portfolio project *is* the coursework.

**When:** this starts after the local Stripe test run. Bring the notebook.

## What we're building

```mermaid
flowchart LR
  U["Shopper"] --> R53["Route 53<br/>filthycasual.com"]
  R53 --> CF["CloudFront<br/>(HTTPS via ACM)"]
  CF -->|"default"| S3[("S3<br/>React storefront")]
  CF -->|"/api/* · /admin/* · /static/*"| ALB["Application<br/>Load Balancer"]
  subgraph VPC["VPC (2 Availability Zones)"]
    ALB --> ECS["ECS Fargate<br/>Django + gunicorn"]
    ECS --> RDS[("RDS PostgreSQL")]
  end
  ECS --> SM["Secrets Manager<br/>Django key · Stripe keys"]
  ECS --> CW["CloudWatch<br/>logs · metrics · alarms"]
  ECR[("ECR<br/>container images")] --> ECS
  GH["GitHub Actions<br/>(OIDC, no stored keys)"] --> ECR
  GH --> S3
  STRIPE[("Stripe")] -->|"webhook"| CF
```

- **One domain, two origins.** CloudFront serves the storefront from S3 and sends `/api`, `/admin` and `/static` to the load balancer. The browser only ever talks to one origin, so there's no CORS to configure.
- **Containers on Fargate.** The `api/Dockerfile` already exists. Fargate runs it without us managing servers. (AWS closed App Runner to new customers in April 2026 and points people to ECS, so ECS is the path either way.)
- **Infrastructure as code.** Everything is clicked through once to understand it, then rebuilt in **Terraform**, the tool DevOps job postings ask for most. We also read CloudFormation, because the DevOps Professional exam uses it.

## Ground rules (lesson 0, before anything else)
- **Cost:**
  - A budget with email alerts at small amounts.
  - Tag every resource `project=filthy-casual`.
  - No NAT gateway in the learning setup; it's the classic surprise bill.
  - Tear down lab resources the same day.
- **Security:**
  - MFA on the root user, and no root access keys, ever.
  - Daily work happens as a separate admin user through IAM Identity Center.
  - GitHub deploys with OIDC roles, never with long-lived keys.
- **Free Tier, as of Dec 2026** (check again at sign-up):
  - New accounts get $100 in credits, plus up to $100 more for trying services.
  - The Free plan ends after 6 months or when the credits run out.
  - Joining an AWS Organization ends the credits immediately, so multi-account setup comes last.

## How every lesson runs
1. **Concept:** the mental model, in your notebook, in your own words.
2. **Why:** the trade-off, and what a team would argue about.
3. **Build:** the piece of the store this lesson adds.
4. **Break it:** break it on purpose and fix it. That goes in the SDLC log, the way the store's other bugs do.
5. **Check:** what it costs, and who can reach it.
6. **Interview questions:** answer them out loud.
7. **Notebook checkpoint:** draw it from memory.

## The modules

| # | You learn | You build on the store | Notebook checkpoint |
|---|---|---|---|
| 0 | Regions, AZs, shared responsibility, pricing, billing | The account: root MFA, admin user, budget alerts, CLI | Draw a region with its AZs; who secures what |
| 1 | IAM: users, roles, policies, how a request is allowed or denied | Least-privilege roles for you, for CI, and for the app | Walk one request through policy evaluation |
| 2 | Networking: VPC, CIDR, subnets, route tables, gateways, security groups vs NACLs | The store's VPC across 2 AZs | Subnet a /16 by hand; trace a packet in and out |
| 3 | S3, CloudFront, ACM, Route 53, DNS | **The storefront live on HTTPS** at its own domain | What happens between typing the URL and the first byte |
| 4 | Containers: Docker, ECR, ECS, Fargate, ALB, health checks | **The Django API live** behind the load balancer | Task vs service vs cluster; how a health check gates traffic |
| 5 | RDS Postgres, backups, snapshots, Multi-AZ; Secrets Manager | The real database; secrets out of env files | RPO vs RTO; what Multi-AZ does and doesn't cover |
| 6 | Terraform: state, plan/apply, modules, remote state with locking, environments | Modules 2–5 rebuilt as code, plus a staging copy | Why state exists and what breaks if two people apply |
| 7 | CI/CD: GitHub Actions + OIDC, image builds, rolling and blue/green deploys, rollback | Push to `main` → tests → image → deploy, no hands | The pipeline end to end, and where it fails safe |
| 8 | Observability: CloudWatch logs, metrics, alarms, dashboards, tracing, SLOs | Alarms on errors, latency and failed payments; a runbook | The four golden signals for the store |
| 9 | Security and reliability: WAF, GuardDuty, least-privilege review, restore drill, Well-Architected | A real backup restore; WAF on CloudFront | The six Well-Architected pillars, applied to the store |
| 10 | Pro: AWS Organizations, autoscaling, load testing, game days, cost tuning; EKS compared with ECS (time-boxed lab) | Production and staging in separate accounts; autoscaling proven under load | When you'd pick Kubernetes, and when you wouldn't |

## Certification milestones
- **After module 2:** Cloud Practitioner (optional; the vocabulary).
- **After module 6:** **Solutions Architect – Associate**, the most recognized first cloud certification.
- **After module 8:** CloudOps Engineer – Associate (formerly SysOps Administrator), the operations side.
- **After module 10:** **DevOps Engineer – Professional**, the goal.

## Tools you'll install
AWS CLI v2, Terraform, Docker Desktop, the GitHub CLI, and VS Code with the AWS Toolkit and HashiCorp Terraform extensions.
