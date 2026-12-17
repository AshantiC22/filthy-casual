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
- **Live:** `GET /api/health` and `/api/products` answered through the load balancer (`fc-alb-…elb.amazonaws.com`), with products read from RDS.
- **Target health:** one target, `10.20.1.197`, `healthy`. The load balancer reaches the task by its private IP.
- **Logs in CloudWatch:** 18 migrations ran on the empty RDS database, catalog seeded (49 new variants), gunicorn booted 3 workers.
  From "started 1 tasks" to the first healthy check took about 45 s, well inside the 120 s grace period.
- **Load balancer = 2 nodes:** health checks came from 10.20.1.150 and 10.20.0.6, one per availability zone, each every 15 s.
  My own curl showed up as 10.20.0.6: the app only sees the load balancer (my real IP is in `X-Forwarded-For`).
- **Self-healing:** stopped the task on purpose. The service deregistered it, drained it, started a new task, registered it
  and reached steady state again: 48 s from kill to serving, no human involved. The gap returned 503 because there was only 1 task.
- **Secrets:** the DB username and password came from the RDS-managed secret and the Django key from Parameter Store,
  injected by ECS at start. Nothing secret is in the task definition.
- **Image cache:** rebuild took 2.2 s; the push uploaded 2 of 11 layers.
- **Torn down the same day:** service, load balancer, target group, port 80 rule; database stopped.


## What broke / how I fixed it
| Problem | Cause | Fix |
|---|---|---|
| (caught before deploy) Health check would get 400 forever | The load balancer calls the task by private IP, which isn't in `ALLOWED_HOSTS` | `config/middleware.py` answers `/api/health` before Django's host check and SSL redirect; 2 tests |
| Events showed no replacement after `stop-task` | Asked right after the kill, before the service reacted | Wait about 2 minutes, then read the events again (newest first) |
| `ResourceInUse` deleting the target group | The listener is cleaned up a little after the load balancer is deleted | `Start-Sleep 30`, then delete the target group again |
| Database ran about 10 hours unused | Started it, then paused the lesson overnight | Stop the database whenever the lab pauses for more than an hour |
| Knew the commands but couldn't answer "how does it work" | Focused on running the steps, not the picture | From Lesson 10: picture first, then commands, then a 3-line recap in my own words |

## Interview questions
- **Task definition vs task vs service?** Recipe, one running copy, and the thing that keeps the right number running.
- **Execution role vs task role?** Execution role starts the container (ECR pull, secrets, logs). Task role is the app's own AWS permissions.
- **How do secrets reach the container?** `secrets` in the task definition point at Secrets Manager or Parameter Store; ECS injects them as env vars at start, using the execution role.
- **Why did the health check need special handling?** The ALB calls the task by private IP, which isn't in `ALLOWED_HOSTS`; the health endpoint answers before Django's host check.
- **Tasks in public or private subnets?** Private plus NAT gateway or VPC endpoints in production. Here public with a public IP, locked down by the security group, because there's no NAT.
- **What happens if a task dies?** The service notices the count is below desired and starts a replacement; the ALB only sends traffic once it passes health checks.

## Resume line
Deployed a containerized Django API to Amazon ECS on Fargate behind an Application Load Balancer, with health checks, a startup grace period and CloudWatch logging. Injected database and Django secrets at runtime from Secrets Manager and Parameter Store through a least-privilege execution role, and proved self-healing by killing the running task: the service replaced it and was serving again in 48 seconds.
