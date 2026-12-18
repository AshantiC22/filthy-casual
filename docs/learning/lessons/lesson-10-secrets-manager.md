# Lesson 10: Secrets Manager

## Goal
Get the Stripe keys out of `.env` files and into Secrets Manager, inject them into the container the same way as the
database password, prove it with a one-off task, and rotate the database password without breaking the app.

## The picture
Secrets live in AWS (Secrets Manager or Parameter Store). The task definition holds only their addresses (ARNs).
At start, ECS wears the execution role, fetches the values and sets them as env vars inside the container.
Nobody types, sees or commits a secret.

## Concepts
- **Secrets Manager vs Parameter Store:** Secrets Manager costs $0.40/secret/month and can rotate secrets automatically;
  Parameter Store SecureString is free but rotation is on you.
- **JSON secrets:** one secret holds several keys (`secret_key`, `webhook_secret`); `ARN:key::` picks one.
- **Versions and stages:** each change makes a new version; `AWSCURRENT` is what readers get, `AWSPREVIOUS` the one before.
- **Rotation:** RDS-managed secrets rotate on demand or on a schedule; RDS changes the real password and the secret together.
- **Secrets are read at task start:** running tasks keep the old value; restart them after a rotation (`--force-new-deployment`).
- **run-task with overrides:** start one task with a different command, let it print and exit. Good for checks and one-off jobs (like migrations).

## Lab
See `infra/secrets/lesson-10/README.md`.

## Results

## What broke / how I fixed it
| Problem | Cause | Fix |
|---|---|---|

## Recap in my own words (3 lines)

## Resume line
