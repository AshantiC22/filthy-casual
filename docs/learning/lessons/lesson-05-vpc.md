# Lesson 5: VPC (networking)

**Date:** 2026-12-10 · **Cost:** $0 (no NAT, no public IPs, no endpoints) · **Lab files:** `infra/vpc/lesson-05/`

## Goal
Build the network the backend will live in: a VPC across 2 AZs, 2 public and 2 private subnets,
an internet gateway, a public route table, and chained security groups (ALB → app → DB).

## Concepts
- **VPC:** a private network in one region. **CIDR** `10.20.0.0/16` = 65,536 addresses;
  a `/24` = 256 addresses (5 reserved by AWS).
- **Subnet:** a slice of the VPC in one AZ. Use 2 AZs for high availability (RDS and ALB require it).
- **Route table:** where traffic goes. Every table has the `local` route.
- **IGW:** the internet door. **Public subnet** = its route table has `0.0.0.0/0 → IGW`. That's the only difference from a private one.
- **NAT gateway:** outbound-only internet for private subnets (~$33/month, so we skip it).
- **Security group:** per resource, stateful, allow-only, can reference other SGs.
- **NACL:** per subnet, stateless, ordered allow and deny rules.
- **Cost traps:** NAT gateways, public IPv4 (~$3.60/month each), interface endpoints, cross-AZ data.

## Lab
See `infra/vpc/lesson-05/README.md`. Results:
- A: VPC `fc-vpc` created (10.20.0.0/16), DNS hostnames on.
- B: 4 subnets created (public-a/b, private-a/b) across us-east-2a and us-east-2b.
- C: IGW `fc-igw` attached; `fc-public-rt` has `0.0.0.0/0 → IGW` (`Return: true`) and is associated with both public subnets.
- D: 3 SGs. The ALB allows 443 from `0.0.0.0/0` (`CidrIpv4`). The app allows 8000 with `ReferencedGroupInfo` = the ALB SG. The DB allows 5432 with `ReferencedGroupInfo` = the app SG. `IsEgress: false` means these are inbound rules.
- E: `describe-subnets` table showed all 4 subnets with the right CIDRs and AZs (AWS lists them in no set order).
  `describe-route-tables` on `fc-public-rt` showed `10.20.0.0/16 → local` (Origin CreateRouteTable)
  and `0.0.0.0/0 → igw-…` (Origin CreateRoute), both active.
- Everything stays up ($0) for Lessons 7 to 9.

## Interview questions
- **Public subnet?** A route to an IGW (plus a public IP on the resource).
- **SG vs NACL?** Stateful per resource with allow-only rules, vs stateless per subnet with allow and deny rules.
- **Private internet access?** A NAT gateway, or VPC endpoints for AWS services (the S3 and DynamoDB gateway endpoints are free).
- **Why 2 AZs?** High availability, and RDS/ALB require it.
- **3-tier design?** ALB in public subnets; app and DB in private subnets; SGs chained by reference.

## What broke / how I fixed it
| Problem | Cause | Fix |
|---|---|---|
| `$pubA $pubB $privA $privB` gave "Unexpected token" | PowerShell parses bare variables side by side as code | Wrap them in double quotes: `"$pubA $pubB"` (string interpolation) |
| `a$vpc = ...` gave "not recognized as the name of a cmdlet" | A stray `a` made PowerShell read it as a command name. The command failed, so no extra VPC was made | Retyped it correctly. A failed line creates nothing |
| `$pubA` printed nothing | The create-subnet commands hadn't been run yet | Run them; a variable only holds what a command stored in it |

## Resume line
Designed and built a multi-AZ AWS VPC (public and private subnets, internet gateway, route tables)
with a 3-tier security-group chain (ALB → app → database) using the AWS CLI.
