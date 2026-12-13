# Lesson 6: EC2 (virtual servers)

**Date:** 2026-12-13 · **Cost:** ~2¢/hour while running (t3.micro + public IPv4), from credits · **Lab files:** `infra/ec2/lesson-06/`

## Goal
Launch a web server into my VPC's public subnet, set it up automatically with user data, reach it from
my IP only, get a shell **without SSH keys** (Session Manager), prove the security group works, then terminate.

## Concepts
- **EC2 instance:** a virtual server. You pay by the second while it runs.
- **AMI:** the disk image it boots from. Get the latest Amazon Linux 2023 through a public SSM parameter
  instead of hard-coding an AMI ID (IDs differ per region and change).
- **Instance type:** the size, e.g. `t3.micro` = 2 vCPU (burstable), 1 GiB RAM. Families: t (burstable),
  m (general), c (compute), r (memory), g (GPU); `g` after the number = Graviton (ARM).
- **User data:** a script that runs once as root on first boot. This is bootstrapping.
- **Instance profile:** how an EC2 instance wears an IAM role. The role's trust policy trusts
  `ec2.amazonaws.com`. Never put access keys on a server.
- **IMDS (instance metadata, 169.254.169.254):** the instance asks it about itself (ID, AZ, IP, role credentials).
  **IMDSv2** (`HttpTokens=required`) needs a session token first, which blocks SSRF credential theft.
- **Session Manager (SSM):** a browser or CLI shell through the SSM agent. No key pair, no port 22, logged.
- **EBS:** the instance's network disk. Stop = disk kept (still billed for storage). Terminate = gone.
- **Pricing models:** On-Demand; Savings Plans / Reserved (1–3 year commit, up to ~72% off);
  Spot (spare capacity, up to ~90% off, can be taken back with a 2-minute warning).
- **Why we'll mostly avoid EC2 for the store:** you patch and scale it yourself. Fargate (Lesson 9)
  runs containers without servers to manage.

## Lab
See `infra/ec2/lesson-06/README.md`. Results:
- 0: found the VPC and `fc-public-a` again by their Name tags.
- A: role `fc-ec2-ssm` (RoleId `AROA…`) trusts `ec2.amazonaws.com`; attached the AWS-managed `AmazonSSMManagedInstanceCore`.
  The instance profile (`AIPA…`) was created with `"Roles": []`, an empty wrapper, until `add-role-to-instance-profile`.
- B: `fc-lab-web-sg` allows port 80 from my IP `/32` only. No port 22.
- C: launched `t3.micro` `fc-lab-web` in `fc-public-a`; `wait instance-running`, then read its public IP.
- D: `curl http://<ip>` returned the lab page: AZ `us-east-2a`, private IP `10.20.0.30` (inside fc-public-a's 10.20.0.0/24).
  Session Manager shell: `whoami` = `ssm-user`; Amazon Linux 2023; nginx `active (running)`; root EBS 8 GB, 21% used;
  cloud-init log ended with `finished ... Up 42.18 seconds`.
- D (door test): revoked the port 80 rule; a blocked request times out (SGs drop silently) instead of being refused.
- E: terminated the instance, deleted the SG, took apart the instance profile and role.
  Verified: instance `terminated`, SG lookup `[]`, instance profile and role `NoSuchEntity`.

## Interview questions
- **Stop vs terminate?** Stop keeps the EBS root disk and gets a new public IP on start; terminate deletes the instance (and the root disk by default).
- **How does an app on EC2 get AWS permissions?** An instance profile (IAM role); IMDS serves temporary credentials.
- **IMDSv1 vs v2?** v2 needs a PUT for a session token, which defends against SSRF.
- **How do you access a server without SSH?** Session Manager: IAM-controlled, no open ports, logged in CloudTrail.
- **Spot vs On-Demand vs Savings Plans?** Interruptible and cheapest / flexible full price / commitment discount.
- **Instance won't serve the page?** Check the SG inbound rule, a public IP, the route to the IGW, the NACL, whether the service is running, and the user data log (`/var/log/cloud-init-output.log`).

## What broke / how I fixed it
| Problem | Cause | Fix |
|---|---|---|
| `cat/etc/os-release`, `df -h/`, `tail -5/var/...` errors | Linux needs a space between a command, its options and its arguments | `cat /etc/os-release`, `df -h /`, `tail -5 /var/...` |
| The page showed `Â·` instead of `·` | The HTML had no charset, so the UTF-8 dot was read as Windows-1252 (mojibake) | Added `<meta charset="utf-8">` to the page in user-data.sh |
| The cloud-init log showed the IMDSv2 token | `set -x` echoes every command, including the token header, into the log | `set +x` around the token lines. Lesson: tracing can leak secrets into logs (this token expired in 5 minutes) |
| `delete-role --role-name fc-ec2-ssmclear` gave NoSuchEntity | Typed `clear` onto the end of the command | Verify by name afterwards: `get-role fc-ec2-ssm` returned NoSuchEntity, so the real delete had already worked |

## Resume line
Launched EC2 instances with least-privilege instance profiles, IMDSv2 and user-data bootstrapping, and managed
them through Systems Manager Session Manager with no SSH keys or open admin ports.
