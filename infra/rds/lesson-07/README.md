# Lesson 7 lab: a private Postgres for the store (RDS)

`fc-db`: PostgreSQL on `db.t4g.micro`, 20 GB gp3, encrypted, **no public access**, in the private subnets,
guarded by `fc-db-sg` (5432 only from `fc-app-sg`). The master password is generated and kept by
**Secrets Manager**; nobody types or sees it. A throwaway test box wearing `fc-app-sg` proves the chain.
Cost: about $15/month while the database runs (from Free plan credits); stop or delete it between lessons.
Full notes: `docs/learning/lessons/lesson-07-rds.md`.

## 0. IDs back (new PowerShell window, repo root)
```powershell
git pull
cd infra\rds\lesson-07
$vpc   = aws ec2 describe-vpcs --filters "Name=tag:Name,Values=fc-vpc" --query "Vpcs[0].VpcId" --output text
$pubA  = aws ec2 describe-subnets --filters "Name=tag:Name,Values=fc-public-a"  --query "Subnets[0].SubnetId" --output text
$privA = aws ec2 describe-subnets --filters "Name=tag:Name,Values=fc-private-a" --query "Subnets[0].SubnetId" --output text
$privB = aws ec2 describe-subnets --filters "Name=tag:Name,Values=fc-private-b" --query "Subnets[0].SubnetId" --output text
$sgApp = aws ec2 describe-security-groups --filters "Name=vpc-id,Values=$vpc" "Name=group-name,Values=fc-app-sg" --query "SecurityGroups[0].GroupId" --output text
$sgDb  = aws ec2 describe-security-groups --filters "Name=vpc-id,Values=$vpc" "Name=group-name,Values=fc-db-sg"  --query "SecurityGroups[0].GroupId" --output text
"$vpc $pubA $privA $privB $sgApp $sgDb"
```

## A. DB subnet group (where RDS may place the database)
```powershell
aws rds create-db-subnet-group --db-subnet-group-name fc-db-subnets --db-subnet-group-description "FILTHY CASUAL private subnets" --subnet-ids $privA $privB --tags Key=project,Value=filthy-casual
```

## B. The database (5-10 minutes)
```powershell
aws rds create-db-instance `
  --db-instance-identifier fc-db --engine postgres --db-instance-class db.t4g.micro `
  --allocated-storage 20 --storage-type gp3 --storage-encrypted `
  --db-name filthycasual --master-username fcadmin --manage-master-user-password `
  --db-subnet-group-name fc-db-subnets --vpc-security-group-ids $sgDb `
  --no-publicly-accessible --no-multi-az --backup-retention-period 1 `
  --tags Key=project,Value=filthy-casual `
  --query "DBInstance.[DBInstanceStatus,Engine,EngineVersion]"
aws rds wait db-instance-available --db-instance-identifier fc-db
aws rds describe-db-instances --db-instance-identifier fc-db --query "DBInstances[0].[DBInstanceStatus,Endpoint.Address,Endpoint.Port,AvailabilityZone,PubliclyAccessible,StorageEncrypted]"
$secretArn = aws rds describe-db-instances --db-instance-identifier fc-db --query "DBInstances[0].MasterUserSecret.SecretArn" --output text
```

## C. Test box that wears the app's badge
```powershell
$acct = aws sts get-caller-identity --query Account --output text
(Get-Content box-policy.template.json) -replace 'SECRET_ARN', $secretArn -replace 'ACCOUNT_ID', $acct | Set-Content box-policy.local.json
aws iam create-role --role-name fc-db-lab-box --assume-role-policy-document file://../../ec2/lesson-06/ec2-trust-policy.json --tags Key=project,Value=filthy-casual
aws iam attach-role-policy --role-name fc-db-lab-box --policy-arn arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore
aws iam put-role-policy --role-name fc-db-lab-box --policy-name read-db-secret --policy-document file://box-policy.local.json
aws iam create-instance-profile --instance-profile-name fc-db-lab-box
aws iam add-role-to-instance-profile --instance-profile-name fc-db-lab-box --role-name fc-db-lab-box
Start-Sleep 15   # IAM is eventually consistent
$box = aws ec2 run-instances `
  --image-id resolve:ssm:/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64 `
  --instance-type t3.micro --subnet-id $pubA --associate-public-ip-address `
  --security-group-ids $sgApp --iam-instance-profile Name=fc-db-lab-box `
  --metadata-options HttpTokens=required --user-data file://box-user-data.sh `
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=fc-db-lab-box},{Key=project,Value=filthy-casual}]' `
  --query "Instances[0].InstanceId" --output text
aws ec2 wait instance-status-ok --instance-ids $box
```

## D. Connect (Session Manager shell on fc-db-lab-box)
```bash
export AWS_DEFAULT_REGION=us-east-2
HOST=$(aws rds describe-db-instances --db-instance-identifier fc-db --query "DBInstances[0].Endpoint.Address" --output text)
ARN=$(aws rds describe-db-instances --db-instance-identifier fc-db --query "DBInstances[0].MasterUserSecret.SecretArn" --output text)
export PGPASSWORD=$(aws secretsmanager get-secret-value --secret-id "$ARN" --query SecretString --output text | jq -r .password)
psql "host=$HOST user=fcadmin dbname=filthycasual sslmode=require"
```
Then paste the contents of `lab.sql` into psql. `\q` to leave.

## E. Prove it's private (back in PowerShell at home)
```powershell
$dbHost = aws rds describe-db-instances --db-instance-identifier fc-db --query "DBInstances[0].Endpoint.Address" --output text
Resolve-DnsName $dbHost | Select-Object Name, IPAddress     # a 10.20.10.x / 10.20.11.x private address
Test-NetConnection $dbHost -Port 5432 -WarningAction SilentlyContinue | Select-Object TcpTestSucceeded   # False
```

## F. Clean up
Test box (today):
```powershell
aws ec2 terminate-instances --instance-ids $box
aws ec2 wait instance-terminated --instance-ids $box
aws iam remove-role-from-instance-profile --instance-profile-name fc-db-lab-box --role-name fc-db-lab-box
aws iam delete-instance-profile --instance-profile-name fc-db-lab-box
aws iam detach-role-policy --role-name fc-db-lab-box --policy-arn arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore
aws iam delete-role-policy --role-name fc-db-lab-box --policy-name read-db-secret
aws iam delete-role --role-name fc-db-lab-box
```
Database between lessons (pick one):
```powershell
aws rds stop-db-instance --db-instance-identifier fc-db     # pauses compute; storage still billed; AWS restarts it after 7 days
aws rds delete-db-instance --db-instance-identifier fc-db --final-db-snapshot-identifier fc-db-final   # gone, snapshot kept
```
