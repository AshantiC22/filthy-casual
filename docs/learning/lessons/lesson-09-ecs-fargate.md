# Lesson 9: ECS Fargate + Application Load Balancer

## Goal
Run the API image from ECR as a Fargate task behind an internet-facing load balancer, connected to the private RDS
database, with every secret injected by ECS and every log line in CloudWatch.

## Concepts
- **ECS:** AWS's container scheduler. **Cluster** = the group; **task definition** = the recipe (image, CPU, memory,
  ports, env vars, secrets, logs); **task** = one running copy; **service** = keeps N tasks running and replaces any that die.
- **Fargate:** AWS runs the server under the container. No EC2 instance to patch.
- **awsvpc networking:** every task gets its own network card, private IP and security group, like a tiny EC2 instance.
- **Task execution role vs task role:** the execution role is what ECS uses to *start* the task (pull the image,
  read secrets, write logs). The task role is what the *app* uses to call AWS. This app needs no task role yet.
- **Secrets injection:** the task definition names a Secrets Manager secret (and a JSON key in it) or a Parameter Store
  parameter; ECS reads it at start and sets it as an env var. The value never appears in the task definition.
- **Application Load Balancer:** listener (port 80) → target group (the tasks' IPs on 8000) → health checks decide
  who gets traffic.
- **Health check grace period:** how long the service ignores failed health checks while a new task starts.
- **Public subnet + public IP vs NAT:** no NAT gateway here, so the task needs a public IP to reach ECR/Secrets/Logs;
  the security group still only trusts the load balancer.

## Lab
See `infra/ecs/lesson-09/README.md`.

## Results

## What broke / how I fixed it
| Problem | Cause | Fix |
|---|---|---|

## Interview questions
- **Task definition vs task vs service?** Recipe, one running copy, and the thing that keeps the right number running.
- **Execution role vs task role?** Execution role starts the container (ECR pull, secrets, logs). Task role is the app's own AWS permissions.
- **How do secrets reach the container?** `secrets` in the task definition point at Secrets Manager or Parameter Store; ECS injects them as env vars at start, using the execution role.
- **Why did the health check need special handling?** The ALB calls the task by private IP, which isn't in `ALLOWED_HOSTS`; the health endpoint answers before Django's host check.
- **Tasks in public or private subnets?** Private plus NAT gateway or VPC endpoints in production. Here public with a public IP, locked down by the security group, because there's no NAT.
- **What happens if a task dies?** The service notices the count is below desired and starts a replacement; the ALB only sends traffic once it passes health checks.

## Resume line
