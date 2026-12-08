# Lesson 0: the AWS account, secured

**Completed:** Dec 8, 2026 · **Region:** us-east-2 (Ohio)

## What I set up
- **Account:** a new AWS account on the Free plan ($100 credits, 6 months). Registration was finished (payment method, phone, Basic support) so services unlocked.
- **Login security:** MFA on my AWS Builder ID, a recovery email, and 2FA on GitHub, since the Builder ID signs in through GitHub.
- **Cost guardrail:** a zero-spend budget alert in Billing and Cost Management. Budgets alert; they don't stop spending. The Free plan's credit limit is the cap.
- **IAM review:** 11 AWS-created roles (mostly service-linked; left alone). 0 IAM users, which is correct: people sign in through federation, programs use roles.
- **CLI:** AWS CLI v2 with `aws login --profile filthy-casual`. These are short-lived credentials from the console sign-in, and no access keys are stored. `AWS_PROFILE` is set so commands use this profile by default.

## What broke and how I fixed it
| Problem | Cause | Fix |
| --- | --- | --- |
| IAM redirected to "Complete your account setup" | Quick-start signup without a payment method or phone verification | Finished registration; the account activated within a day |
| `aws login` refused to run | The `default` profile held old long-lived access keys from an earlier project | Used a named profile instead |
| `aws sts get-caller-identity` → `InvalidClientTokenId` on `default` | The old keys were already dead | Removed them from `~/.aws/credentials` |
| `$env.AWS_PROFILE = ...` → PropertyNotFound | PowerShell typo: environment variables use `$env:` with a colon | `$env:AWS_PROFILE = "filthy-casual"` |

## Concepts
- **Region vs AZ:** a region is a geographic area; AZs are isolated data centres inside it. Run across 2+ AZs for high availability.
- **Shared responsibility:** AWS secures the cloud; I secure what I put in it.
- **Root user:** the master key. MFA on, no access keys, not for daily work.
- **IAM:** users, groups, roles and policies. Default deny; an explicit allow lets a request through; an explicit deny always wins. Least privilege.
- **STS:** issues temporary credentials. My CLI identity is `assumed-role/AccountFullAccessRole/...`, a role worn temporarily, not a user.
- **ARN:** `arn:aws:<service>::<account>:<resource>`, AWS's full name for anything.
- **Debug order for access problems:** `aws sts get-caller-identity` first. `InvalidClientTokenId` means the key doesn't exist, `ExpiredToken` means log in again, and `AccessDenied` means a valid identity without permission.

## Resume line
Set up an AWS account following security best practices: MFA, federated sign-in, zero-spend budget alerting, and short-lived CLI credentials with no stored access keys; found and retired stale long-lived keys.
