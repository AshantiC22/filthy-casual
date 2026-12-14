# Lesson 7: RDS (managed Postgres)

**Date:** 2026-12-13 · **Cost:** ~$15/month while running (db.t4g.micro ~$12 + 20 GB gp3 + secret $0.40), from credits · **Lab:** `infra/rds/lesson-07/`

## Goal
Give the store's Django API a real database: PostgreSQL on RDS in the private subnets, reachable only
from things wearing `fc-app-sg`, with a password nobody ever sees (Secrets Manager).

## Concepts
- **RDS:** AWS runs the database server for you: installs, patches, backups, failover. You still own
  schema, queries, indexes and sizing. Engines: PostgreSQL, MySQL, MariaDB, SQL Server, Oracle, Db2; Aurora is AWS's own engine.
- **Instance class:** `db.t4g.micro` = 2 vCPU burstable Graviton, 1 GiB RAM. The smallest, and on the Free plan.
- **Storage:** gp3 SSD, 20 GB minimum; can grow, never shrink.
- **DB subnet group:** the private subnets (2+ AZs) RDS may place the database in.
- **Multi-AZ vs read replica:**
  - Multi-AZ = a standby copy in another AZ, synchronous, automatic failover. It's for **availability**.
  - Read replica = asynchronous copies you can read from. It's for **read scaling**.
- **Backups:**
  - Automated backups plus transaction logs give point-in-time restore within the retention window.
  - Manual snapshots stay until you delete them.
  - Restoring always creates a *new* instance.
- **Encryption:** at rest with KMS (choose it at creation), in transit with TLS (`sslmode=require`).
- **Managed master password:** RDS stores the password in Secrets Manager and can rotate it. Apps read it with IAM permission.
- **Parameter group:** database settings (like `postgresql.conf`). Changing some needs a reboot.
- **Stop vs delete:**
  - A stopped database still bills storage, and AWS restarts it after 7 days.
  - Delete with a final snapshot to pause longer.

## Lab
See `infra/rds/lesson-07/README.md`. Results:
- A: subnet group `fc-db-subnets` = fc-private-a (us-east-2a) + fc-private-b (us-east-2b), status Complete.
- B: `create-db-instance` returned `creating`, `postgres`, `18.3` (AWS's default version when none is given).
  About 20 minutes later: `available`, endpoint `fc-db.<id>.us-east-2.rds.amazonaws.com`, port 5432,
  placed in us-east-2a, `PubliclyAccessible: false`, `StorageEncrypted: true`.
- C: role `fc-db-lab-box` (EC2 trust reused from Lesson 6) + SSM + inline `read-db-secret` (one secret, one DB);
  instance profile; test box launched in fc-public-a wearing `fc-app-sg`; `wait instance-status-ok` passed.

## Interview questions
- **Multi-AZ vs read replicas?** Availability (a standby with automatic failover) vs read scaling (async readable copies).
- **How does an app get the DB password?** Secrets Manager, through the app's IAM role. Never in code or env files committed to git.
- **How do you keep a database private?** Private subnets, no public access, and an SG that only allows the app's SG.
- **RPO/RTO with RDS?** PITR gives an RPO of about 5 minutes. Multi-AZ failover gives an RTO of 1–2 minutes. A snapshot restore takes longer.
- **RDS vs Postgres on EC2?** RDS removes patching, backups and failover work; EC2 gives full control (superuser, any extension) and more ops work.

## What broke / how I fixed it
| Problem | Cause | Fix |
|---|---|---|
| Two test boxes were running | The `run-instances` block was pasted twice; `$box` only kept the second ID | Found both by Name tag, terminated the one that wasn't `$box`. `run-instances` isn't idempotent unless you pass `--client-token` |
