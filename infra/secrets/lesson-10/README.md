# Lesson 10: Secrets Manager (Stripe keys, rotation, run-task)

Run from the repo root in PowerShell unless a step says otherwise. Region: us-east-2.

**The picture:** secrets live in two AWS stores. The app never holds a secret in code, in git, or in the task definition.
The task definition only holds *addresses* (ARNs). When a task starts, ECS (wearing the execution role) fetches the values
and hands them to the container as environment variables.

| Secret | Store | Why there |
|---|---|---|
| DB username + password | Secrets Manager (`rds!db-…`, made by RDS in Lesson 7) | RDS rotates it for us |
| Django secret key | Parameter Store `/fc/django-secret-key` (Lesson 9) | Free; doesn't need rotation |
| Stripe secret key + webhook secret | Secrets Manager `fc/stripe` (this lesson) | Third-party key, one JSON secret, can rotate later |

**Cost:** $0.40/month for the new secret (prorated). No load balancer this lesson: one-off tasks run, print, and stop
(about $0.001 each). RDS about $0.02/hour while it's started.

## 0. Start of session
```powershell
aws login
cd C:\Users\Ashanti\Projects\filthy-casual
git pull
. .\infra\ids.ps1
aws rds start-db-instance --db-instance-identifier fc-db --query "DBInstance.DBInstanceStatus"
$dbSecretArn = aws rds describe-db-instances --db-instance-identifier fc-db --query "DBInstances[0].MasterUserSecret.SecretArn" --output text
$dbHost = aws rds describe-db-instances --db-instance-identifier fc-db --query "DBInstances[0].Endpoint.Address" --output text
$image = (aws ecs describe-task-definition --task-definition fc-api --query "taskDefinition.containerDefinitions[0].image" --output text)
```
`$image` is read back from Lesson 9's task definition, so you don't rebuild anything.

## A. Store the Stripe test keys without them ever showing on screen
Get them from the Stripe dashboard in **test mode**: Developers → API keys → Secret key (`sk_test_…`).
Webhook signing secret (`whsec_…`): Developers → Webhooks, or `stripe listen`. No webhook yet? Type `whsec_placeholder`.
```powershell
$sk = [Net.NetworkCredential]::new('', (Read-Host -AsSecureString 'Stripe TEST secret key')).Password
$wh = [Net.NetworkCredential]::new('', (Read-Host -AsSecureString 'Stripe webhook secret')).Password
$tmp = Join-Path $env:TEMP 'fc-stripe.json'
[IO.File]::WriteAllText($tmp, (@{ secret_key = $sk; webhook_secret = $wh } | ConvertTo-Json -Compress))
$stripeArn = aws secretsmanager create-secret --name fc/stripe --description "Stripe test keys for the FILTHY CASUAL API" `
  --secret-string "file://$tmp" --tags Key=project,Value=filthy-casual --query ARN --output text
Remove-Item $tmp; Remove-Variable sk, wh
$stripeArn
aws secretsmanager describe-secret --secret-id fc/stripe --query "[Name,KmsKeyId,LastChangedDate]"
```
Never paste the keys in chat or commit them. If `sk_live_` ever shows up, stop: that's a real-money key.

## B. Let the execution role read the new secret
```powershell
$acct = aws sts get-caller-identity --query Account --output text
cd infra\secrets\lesson-10
(Get-Content exec-secrets-policy.template.json) -replace 'DB_SECRET_ARN', $dbSecretArn -replace 'STRIPE_SECRET_ARN', $stripeArn `
  -replace 'ACCOUNT_ID', $acct | Set-Content exec-secrets-policy.local.json
aws iam put-role-policy --role-name fc-ecs-exec --policy-name read-app-secrets --policy-document file://exec-secrets-policy.local.json
aws iam get-role-policy --role-name fc-ecs-exec --policy-name read-app-secrets --query "PolicyDocument.Statement[].Resource"
```
Same policy name as Lesson 9, so this **replaces** it: now 2 secrets + 1 parameter, still nothing else.

## C. Task definition revision 2 (adds the Stripe secrets)
```powershell
(Get-Content taskdef.template.json) -replace 'ACCOUNT_ID', $acct -replace 'IMAGE_URI', $image -replace 'ALLOWED_HOST', 'localhost' `
  -replace 'DB_HOST_NAME', $dbHost -replace 'DB_SECRET_ARN', $dbSecretArn -replace 'STRIPE_SECRET_ARN', $stripeArn | Set-Content taskdef.local.json
aws ecs register-task-definition --cli-input-json file://taskdef.local.json --query "taskDefinition.[family,revision,status]"
aws ecs describe-task-definition --task-definition fc-api --query "taskDefinition.containerDefinitions[0].secrets[].[name,valueFrom]" --output table
```
The table shows names and **ARNs only**: anyone who can read the task definition still can't read a secret.

## D. Prove the app gets the Stripe key (a one-off task, no load balancer)
```powershell
$net = "awsvpcConfiguration={subnets=[$pubA],securityGroups=[$sgApp],assignPublicIp=ENABLED}"
$t = aws ecs run-task --cluster fc-cluster --task-definition fc-api --launch-type FARGATE --network-configuration $net `
  --overrides file://check-stripe.overrides.json --query "tasks[0].taskArn" --output text
aws ecs wait tasks-stopped --cluster fc-cluster --tasks $t
aws ecs describe-tasks --cluster fc-cluster --tasks $t --query "tasks[0].[stoppedReason,containers[0].exitCode]"
aws logs tail /ecs/fc-api --since 10m
```
Expect exit code 0 and `stripe key loaded: sk_test_... length 107` (length varies). Only the `sk_test_` prefix prints.

## E. Rotate the database password and prove nothing broke
```powershell
aws rds wait db-instance-available --db-instance-identifier fc-db
aws secretsmanager list-secret-version-ids --secret-id $dbSecretArn --query "Versions[].[VersionId,join(',',VersionStages)]" --output table
aws secretsmanager rotate-secret --secret-id $dbSecretArn --query "VersionId"
Start-Sleep 60
aws secretsmanager list-secret-version-ids --secret-id $dbSecretArn --query "Versions[].[VersionId,join(',',VersionStages)]" --output table
$t = aws ecs run-task --cluster fc-cluster --task-definition fc-api --launch-type FARGATE --network-configuration $net `
  --overrides file://check-db.overrides.json --query "tasks[0].taskArn" --output text
aws ecs wait tasks-stopped --cluster fc-cluster --tasks $t
aws ecs describe-tasks --cluster fc-cluster --tasks $t --query "tasks[0].containers[0].exitCode"
aws logs tail /ecs/fc-api --since 5m
```
Before: one version, `AWSCURRENT`. After: the new one is `AWSCURRENT`, the old one `AWSPREVIOUS`. The new task fetched
the new password at start and listed the migrations (`[X] 0001_initial`). A task that was **already running** would keep the
old password until restarted: on a live service you'd follow a rotation with `aws ecs update-service --force-new-deployment`.

## F. Clean up
```powershell
cd ..\..\..
aws rds stop-db-instance --db-instance-identifier fc-db --query "DBInstance.DBInstanceStatus"
```
Kept: the `fc/stripe` secret ($0.40/month; Lessons 12 and 13 deploy with it) and task definition revision 2.
One-off tasks stop by themselves; nothing else is left running.
