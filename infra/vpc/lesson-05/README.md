# Lesson 5 lab: the FILTHY CASUAL network

One VPC (`10.20.0.0/16`) in us-east-2 across 2 AZs: 2 public subnets (load balancer), 2 private
subnets (API, database), an internet gateway, a public route table and 3 tiered security groups.
Cost: $0 (no NAT gateway, no public IPs, no endpoints). It stays up for Lessons 7 to 9.
Full notes: `docs/learning/lessons/lesson-05-vpc.md`.

| Subnet | CIDR | AZ | Route to internet |
|---|---|---|---|
| fc-public-a | 10.20.0.0/24 | us-east-2a | yes (IGW) |
| fc-public-b | 10.20.1.0/24 | us-east-2b | yes (IGW) |
| fc-private-a | 10.20.10.0/24 | us-east-2a | no |
| fc-private-b | 10.20.11.0/24 | us-east-2b | no |

## A. VPC
```powershell
$vpc = aws ec2 create-vpc --cidr-block 10.20.0.0/16 --tag-specifications 'ResourceType=vpc,Tags=[{Key=Name,Value=fc-vpc},{Key=project,Value=filthy-casual}]' --query Vpc.VpcId --output text
$vpc
aws ec2 modify-vpc-attribute --vpc-id $vpc --enable-dns-hostnames Value=true
```

## B. Subnets
```powershell
$pubA  = aws ec2 create-subnet --vpc-id $vpc --cidr-block 10.20.0.0/24  --availability-zone us-east-2a --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=fc-public-a},{Key=project,Value=filthy-casual}]'  --query Subnet.SubnetId --output text
$pubB  = aws ec2 create-subnet --vpc-id $vpc --cidr-block 10.20.1.0/24  --availability-zone us-east-2b --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=fc-public-b},{Key=project,Value=filthy-casual}]'  --query Subnet.SubnetId --output text
$privA = aws ec2 create-subnet --vpc-id $vpc --cidr-block 10.20.10.0/24 --availability-zone us-east-2a --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=fc-private-a},{Key=project,Value=filthy-casual}]' --query Subnet.SubnetId --output text
$privB = aws ec2 create-subnet --vpc-id $vpc --cidr-block 10.20.11.0/24 --availability-zone us-east-2b --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=fc-private-b},{Key=project,Value=filthy-casual}]' --query Subnet.SubnetId --output text
"$pubA $pubB $privA $privB"
```

## C. Internet gateway + public route table
```powershell
$igw = aws ec2 create-internet-gateway --tag-specifications 'ResourceType=internet-gateway,Tags=[{Key=Name,Value=fc-igw},{Key=project,Value=filthy-casual}]' --query InternetGateway.InternetGatewayId --output text
aws ec2 attach-internet-gateway --internet-gateway-id $igw --vpc-id $vpc
$rtPub = aws ec2 create-route-table --vpc-id $vpc --tag-specifications 'ResourceType=route-table,Tags=[{Key=Name,Value=fc-public-rt},{Key=project,Value=filthy-casual}]' --query RouteTable.RouteTableId --output text
aws ec2 create-route --route-table-id $rtPub --destination-cidr-block 0.0.0.0/0 --gateway-id $igw
aws ec2 associate-route-table --route-table-id $rtPub --subnet-id $pubA
aws ec2 associate-route-table --route-table-id $rtPub --subnet-id $pubB
```
Private subnets stay on the VPC's main route table (only the `local` route).

## D. Security groups (each tier only trusts the tier in front of it)
```powershell
$sgAlb = aws ec2 create-security-group --group-name fc-alb-sg --description "Load balancer: HTTPS from the internet" --vpc-id $vpc --query GroupId --output text
$sgApp = aws ec2 create-security-group --group-name fc-app-sg --description "Django API: only from the load balancer" --vpc-id $vpc --query GroupId --output text
$sgDb  = aws ec2 create-security-group --group-name fc-db-sg  --description "Postgres: only from the API" --vpc-id $vpc --query GroupId --output text
aws ec2 authorize-security-group-ingress --group-id $sgAlb --protocol tcp --port 443  --cidr 0.0.0.0/0
aws ec2 authorize-security-group-ingress --group-id $sgApp --protocol tcp --port 8000 --source-group $sgAlb
aws ec2 authorize-security-group-ingress --group-id $sgDb  --protocol tcp --port 5432 --source-group $sgApp
```

## E. Check
```powershell
aws ec2 describe-subnets --filters "Name=vpc-id,Values=$vpc" --query "Subnets[].[Tags[?Key=='Name']|[0].Value,CidrBlock,AvailabilityZone]" --output table
aws ec2 describe-route-tables --route-table-ids $rtPub --query "RouteTables[].Routes[]" --output table
aws ec2 describe-security-groups --group-ids $sgDb --query "SecurityGroups[].IpPermissions[]"
```
Console: VPC → Your VPCs → fc-vpc → **Resource map** draws the whole thing.

## Cleanup (after the backend lessons)
Delete in reverse: SG rules/SGs → route table associations → route table → detach + delete IGW → subnets → VPC.
