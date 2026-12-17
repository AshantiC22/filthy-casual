# Lesson 9: Run the API on ECS Fargate behind a load balancer

Run from the repo root in PowerShell unless a step says otherwise. Region: us-east-2.
The image from Lesson 8 runs as a Fargate task, behind an Application Load Balancer, talking to the RDS database
from Lesson 7. Passwords go from Secrets Manager / Parameter Store straight into the container; nobody types them.

**Cost while it's up** (tear down the same day): load balancer about $0.03/hour with its public IPs, one Fargate task
(0.25 vCPU, 0.5 GB) about $0.015/hour with its public IP, RDS about $0.02/hour. A 3-hour lab is well under $1.

**Why the task runs in the public subnets:** the VPC has no NAT gateway (Lesson 5 kept it at $0). A task in a private
subnet couldn't reach ECR, Secrets Manager or CloudWatch Logs. So the task gets a public IP for outbound calls, and
`fc-app-sg` still only lets the load balancer in. In production you'd use private subnets plus a NAT gateway
(about $32/month) or VPC endpoints (about $7/month each, per AZ).

## 0. Start of session
```powershell
aws login
cd C:\Users\Ashanti\Projects\filthy-casual
git pull
. .\infra\ids.ps1
aws rds start-db-instance --db-instance-identifier fc-db --query "DBInstance.DBInstanceStatus"
```
The database takes 5 to 10 minutes to start. Do Part A while it does.

## A. Build and push an image with the health-check fix
This commit adds `config/middleware.py`: the load balancer checks the task by its private IP, which Django would
refuse (not in `ALLOWED_HOSTS`). The middleware answers `/api/health` before that check.
```powershell
docker desktop start
docker build --provenance=false -t fc-api:dev ./api
$repo = aws ecr describe-repositories --repository-names filthy-casual/api --query "repositories[0].repositoryUri" --output text
aws configure export-credentials --format powershell | Invoke-Expression
$tag = git rev-parse --short HEAD
docker tag fc-api:dev "${repo}:$tag"
docker push "${repo}:$tag"
Remove-Item Env:AWS_ACCESS_KEY_ID, Env:AWS_SECRET_ACCESS_KEY, Env:AWS_SESSION_TOKEN, Env:AWS_CREDENTIAL_EXPIRATION
$image = "${repo}:$tag"
$image
```

## B. The Django secret key in Parameter Store
```powershell
$k = python -c "import secrets; print(secrets.token_hex(32))"
aws ssm put-parameter --name /fc/django-secret-key --type SecureString --value $k --tags Key=project,Value=filthy-casual
Remove-Variable k
aws ssm describe-parameters --parameter-filters "Key=Name,Values=/fc/django-secret-key" --query "Parameters[0].[Name,Type]"
```
Parameter Store standard parameters are free. `SecureString` = encrypted with KMS (the AWS-managed `aws/ssm` key).

## C. The task execution role (what ECS uses to start the task)
```powershell
$acct = aws sts get-caller-identity --query Account --output text
$secretArn = aws rds describe-db-instances --db-instance-identifier fc-db --query "DBInstances[0].MasterUserSecret.SecretArn" --output text
cd infra\ecs\lesson-09
aws iam create-role --role-name fc-ecs-exec --assume-role-policy-document file://ecs-tasks-trust-policy.json --tags Key=project,Value=filthy-casual --query Role.Arn
aws iam attach-role-policy --role-name fc-ecs-exec --policy-arn arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy
(Get-Content exec-secrets-policy.template.json) -replace 'SECRET_ARN', $secretArn -replace 'ACCOUNT_ID', $acct | Set-Content exec-secrets-policy.local.json
aws iam put-role-policy --role-name fc-ecs-exec --policy-name read-app-secrets --policy-document file://exec-secrets-policy.local.json
cd ..\..\..
```
The managed policy covers pulling from ECR and writing logs. The inline policy adds exactly one secret and one parameter.
No task role: the app itself doesn't call any AWS service yet.

## D. Load balancer
```powershell
$myIp = (Invoke-RestMethod https://checkip.amazonaws.com).Trim()
aws ec2 authorize-security-group-ingress --group-id $sgAlb --protocol tcp --port 80 --cidr "$myIp/32"

$alb = aws elbv2 create-load-balancer --name fc-alb --type application --scheme internet-facing `
  --subnets $pubA $pubB --security-groups $sgAlb --tags Key=project,Value=filthy-casual `
  --query "LoadBalancers[0].LoadBalancerArn" --output text
$albDns = aws elbv2 describe-load-balancers --load-balancer-arns $alb --query "LoadBalancers[0].DNSName" --output text

$tg = aws elbv2 create-target-group --name fc-api-tg --protocol HTTP --port 8000 --vpc-id $vpc --target-type ip `
  --health-check-path /api/health --health-check-interval-seconds 15 --healthy-threshold-count 2 --matcher HttpCode=200 `
  --query "TargetGroups[0].TargetGroupArn" --output text

aws elbv2 create-listener --load-balancer-arn $alb --protocol HTTP --port 80 `
  --default-actions "Type=forward,TargetGroupArn=$tg" --query "Listeners[0].ListenerArn" --output text
$albDns
```
Port 80 is open to **your IP only**. HTTPS on 443 comes with a domain and certificate (Lesson 4).

## E. Cluster, log group, task definition
```powershell
aws ecs create-cluster --cluster-name fc-cluster --tags key=project,value=filthy-casual --query "cluster.status"
aws logs create-log-group --log-group-name /ecs/fc-api
aws logs put-retention-policy --log-group-name /ecs/fc-api --retention-in-days 7

$dbHost = aws rds describe-db-instances --db-instance-identifier fc-db --query "DBInstances[0].Endpoint.Address" --output text
aws rds wait db-instance-available --db-instance-identifier fc-db

cd infra\ecs\lesson-09
(Get-Content taskdef.template.json) -replace 'ACCOUNT_ID', $acct -replace 'IMAGE_URI', $image `
  -replace 'ALB_DNS', $albDns -replace 'DB_HOST_NAME', $dbHost -replace 'SECRET_ARN', $secretArn | Set-Content taskdef.local.json
aws ecs register-task-definition --cli-input-json file://taskdef.local.json --query "taskDefinition.[family,revision,status]"
cd ..\..\..
```

## F. Service
```powershell
aws ecs create-service --cluster fc-cluster --service-name fc-api --task-definition fc-api `
  --desired-count 1 --launch-type FARGATE `
  --network-configuration "awsvpcConfiguration={subnets=[$pubA,$pubB],securityGroups=[$sgApp],assignPublicIp=ENABLED}" `
  --load-balancers "targetGroupArn=$tg,containerName=api,containerPort=8000" `
  --health-check-grace-period-seconds 120 `
  --query "service.[serviceName,status,desiredCount]"
aws ecs wait services-stable --cluster fc-cluster --services fc-api
```
`services-stable` waits up to 10 minutes. The grace period gives migrate + seed + gunicorn time to start before the
load balancer's failed checks count.

## G. Prove it
```powershell
curl.exe "http://$albDns/api/health"
curl.exe "http://$albDns/api/products"
aws elbv2 describe-target-health --target-group-arn $tg --query "TargetHealthDescriptions[].[Target.Id,TargetHealth.State]" --output table
aws logs tail /ecs/fc-api --since 15m
```
**Break it on purpose:** stop the task and watch ECS replace it.
```powershell
$task = aws ecs list-tasks --cluster fc-cluster --service-name fc-api --query "taskArns[0]" --output text
aws ecs stop-task --cluster fc-cluster --task $task --reason "Lesson 9: self-healing test" --query "task.lastStatus"
aws ecs describe-services --cluster fc-cluster --services fc-api --query "services[0].events[0:5].[createdAt,message]" --output table
```

## H. Tear down (same day)
```powershell
aws ecs update-service --cluster fc-cluster --service fc-api --desired-count 0 --query "service.desiredCount"
aws ecs delete-service --cluster fc-cluster --service fc-api --force --query "service.status"
aws elbv2 delete-load-balancer --load-balancer-arn $alb
aws elbv2 wait load-balancers-deleted --load-balancer-arns $alb
Start-Sleep 30   # the listener is cleaned up a little after the load balancer; too soon = ResourceInUse
aws elbv2 delete-target-group --target-group-arn $tg
aws ec2 revoke-security-group-ingress --group-id $sgAlb --protocol tcp --port 80 --cidr "$myIp/32"
aws rds stop-db-instance --db-instance-identifier fc-db --query "DBInstance.DBInstanceStatus"
```
Kept, because they cost nothing (or cents) and Lesson 10 reuses them: the cluster, the task definition, the role,
the parameter, the log group (7-day retention) and the ECR repo.
