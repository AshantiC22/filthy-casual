# Lesson 1: IAM (Identity and Access Management)

**Date:** 2026-12-08 · **Cost:** $0 · **Lab files:** `infra/iam/lesson-01/`

## Goal
Understand how AWS decides "who can do what", then build a least-privilege role
(`fc-lab-readonly`) from JSON kept in the repo and prove that it allows one action and denies the rest.

## Concepts
- **Identities:** users (long-term credentials, avoid), groups (bundles of users), roles (no
  password; assumed for temporary STS credentials). Today's sign-in is itself a role:
  `AccountFullAccessRole`.
- **Policies:** JSON documents with `Effect`, `Action`, `Resource` and an optional `Condition`.
  - Identity-based policies attach to a user, group or role.
  - Resource-based policies attach to a resource, such as an S3 bucket policy.
  - A trust policy is the resource policy on a role. It says who may assume the role.
  - Managed policies are reusable; inline policies are embedded in one identity.
- **Evaluation:** default deny, then an explicit Allow grants access, and an explicit Deny always wins.
- **Least privilege:** grant only the actions you need, on the resources you need.
- **Two halves of a role:** the trust policy answers *who* can become it; the permission policy
  answers *what* it can do.

## Lab
1. Wrote `trust-policy.template.json` (my account may `sts:AssumeRole`) and `readonly-policy.json`
   (`s3:ListAllMyBuckets` only). The account ID is substituted locally into a gitignored
   `*.local.json` file.
2. `aws iam create-role` with tag `project=filthy-casual`, then `aws iam put-role-policy`.
3. `aws sts assume-role` → temporary keys in env vars → `get-caller-identity` shows the role.
4. `aws s3 ls` succeeds; `aws s3 mb` fails with AccessDenied (implicit deny).
5. Cleanup: delete the inline policy, then the role.

### Line by line: what every piece means
**ARN:** AWS's full address for a thing. `arn:aws:iam::<account>:role/fc-lab-readonly` = the role fc-lab-readonly, in IAM, in my account.

**Trust policy (WHO can become the role)**
- `Version: 2012-10-17` is the policy language version, the same in every policy. It is not a date to change.
- `Statement` is the list of rules. `Sid` is a human label for one rule.
- `Effect: Allow` opens a door.
- `Principal: arn:aws:iam::<account>:root` means identities in my own account, not the root user.
- `Action: sts:AssumeRole` is the act of becoming the role. STS hands out the temporary keys.

**Permission policy (WHAT the role can do)**
- `Action: s3:ListAllMyBuckets` is the only thing allowed. Everything else is denied by default.
- `Resource: *` is required, because listing buckets isn't about one bucket.

**Commands**
- `git pull` downloads the new files from GitHub. `cd` moves into the folder.
- `$acct = aws sts get-caller-identity --query Account --output text --profile filthy-casual`: asks AWS
  "who am I?", keeps only the account number as plain text, and stores it in a PowerShell variable.
  `--profile` picks the saved login.
- `Get-Content … -replace … | Set-Content` copies the template with the real account number filled in.
  The `.local.json` copy is gitignored, so the number never reaches GitHub.
- `aws iam create-role` creates the role and attaches the trust policy. `file://` means read the policy
  from a file. `--tags` labels it for cost and ownership tracking.
- `aws iam put-role-policy` attaches the permission policy inline, so it lives and dies with this role.

**Results (2026-12-08): it worked.**
- `create-role` returned the role (RoleId prefix `AROA` = role) with the trust policy echoed back. `put-role-policy` printed nothing, which means success.
- After `assume-role`, `get-caller-identity` showed `assumed-role/fc-lab-readonly/lesson1`.
- `aws s3 ls` was allowed (empty output, because there are no buckets yet).
- `aws s3 mb` failed: `AccessDenied ... not authorized to perform: s3:CreateBucket ... because no
  identity-based policy allows the s3:CreateBucket action`. That is the implicit (default) deny.
- Cleanup done: temp keys removed, inline policy deleted (required before the role), role deleted. $0 spent.

## Interview questions
- **User vs role?** A user has long-term credentials tied to one person or app. A role has no
  credentials of its own; whoever is trusted assumes it and gets temporary ones that expire.
- **How does AWS evaluate a request?** Everything starts denied. An Allow in any applicable policy
  grants it, unless any policy has an explicit Deny, which always wins. (SCPs and permission
  boundaries can cap what an Allow grants.)
- **What is a trust policy?** The role's resource policy, which names the principals that may call
  `sts:AssumeRole`. Without it nobody can use the role, whatever permissions it has.
- **Why prefer roles over access keys?** Temporary credentials expire, so a leak has a short blast
  radius. There is no key rotation to forget, and EC2, Lambda and CI can get them automatically.
- **Managed vs inline policy?** Managed policies are reusable and versioned. Inline policies live
  and die with one identity, which is good for one-off, tightly coupled permissions.
- **How would you debug AccessDenied?** Run `sts get-caller-identity` to check who you really are.
  Then read the error's action and resource, check the identity policies, the resource policy and
  any explicit Deny, and test with the IAM policy simulator.

## What broke / how I fixed it
| Problem | Cause | Fix |
|---|---|---|
| `get-caller-identity` failed with InvalidClientTokenId | The `default` profile held dead keys from an old account | `--profile filthy-casual`, then set `AWS_PROFILE` |
| `$env.AWS_PROFILE = ...` errored with "property cannot be found" | PowerShell env vars use `:`, not `.` | `$env:AWS_PROFILE = "filthy-casual"` |
| `aws s3 mb` got AccessDenied | On purpose: the role only allows `s3:ListAllMyBuckets` | Nothing to fix. It proved least privilege |

**Reading AccessDenied:** it names who (the assumed-role ARN), what (the action), on what (the resource ARN)
and why ("no identity-based policy allows" = implicit deny, not an explicit Deny).

## Resume line
Defined least-privilege IAM roles as version-controlled JSON policies, using STS temporary
credentials instead of long-lived access keys.
