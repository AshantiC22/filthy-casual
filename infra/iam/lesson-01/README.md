# Lesson 1 lab: a least-privilege role

Builds `fc-lab-readonly`, a role that can list S3 buckets and nothing else, then proves it.
Cost: $0 (IAM is free). Full notes: `docs/learning/lessons/lesson-01-iam.md`.

| File | What it is |
|---|---|
| `trust-policy.template.json` | **Who** may assume the role. `ACCOUNT_ID` is filled in locally so the account ID never lands in git. |
| `readonly-policy.json` | **What** the role may do: `s3:ListAllMyBuckets` only. |
| `*.local.json` | Generated, gitignored. |

## Run (PowerShell, repo root)

```powershell
git pull
cd infra\iam\lesson-01
$acct = aws sts get-caller-identity --query Account --output text --profile filthy-casual
(Get-Content trust-policy.template.json) -replace 'ACCOUNT_ID', $acct | Set-Content trust-policy.local.json

# A. create the role and give it its one permission
aws iam create-role --role-name fc-lab-readonly --assume-role-policy-document file://trust-policy.local.json --tags Key=project,Value=filthy-casual --profile filthy-casual
aws iam put-role-policy --role-name fc-lab-readonly --policy-name s3-list-only --policy-document file://readonly-policy.json --profile filthy-casual

# B. become the role (temporary STS credentials, this window only)
$c = (aws sts assume-role --role-arn "arn:aws:iam::${acct}:role/fc-lab-readonly" --role-session-name lesson1 --profile filthy-casual | ConvertFrom-Json).Credentials
Remove-Item Env:AWS_PROFILE
$env:AWS_ACCESS_KEY_ID = $c.AccessKeyId; $env:AWS_SECRET_ACCESS_KEY = $c.SecretAccessKey; $env:AWS_SESSION_TOKEN = $c.SessionToken
aws sts get-caller-identity          # shows assumed-role/fc-lab-readonly/lesson1
aws s3 ls                            # allowed (empty output = no buckets, that's fine)
aws s3 mb s3://fc-lab-deny-test-1234 # denied: AccessDenied on s3:CreateBucket

# C. clean up
Remove-Item Env:AWS_ACCESS_KEY_ID, Env:AWS_SECRET_ACCESS_KEY, Env:AWS_SESSION_TOKEN
aws iam delete-role-policy --role-name fc-lab-readonly --policy-name s3-list-only --profile filthy-casual
aws iam delete-role --role-name fc-lab-readonly --profile filthy-casual
```

Closing the PowerShell window also drops the temporary credentials; they expire on their own after 1 hour.
