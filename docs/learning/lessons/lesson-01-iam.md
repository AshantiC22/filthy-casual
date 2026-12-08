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

Results: _(filled in after running)_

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
| _(filled in during the lab)_ | | |

## Resume line
Defined least-privilege IAM roles as version-controlled JSON policies, using STS temporary
credentials instead of long-lived access keys.
