# Lesson 6 lab: a web server with no SSH keys

Launch one Amazon Linux 2023 `t3.micro` into `fc-public-a`, install nginx with user data, reach it
from my IP only, open a shell with **Session Manager** (no SSH key, no port 22), then terminate it.
Cost: about 2 cents an hour (instance + public IPv4), paid from Free plan credits. **Terminate it the same day.**
Full notes: `docs/learning/lessons/lesson-06-ec2.md`.

## 0. Get the IDs back (new PowerShell window, repo root)
```powershell
git pull
cd infra\ec2\lesson-06
$vpc  = aws ec2 describe-vpcs --filters "Name=tag:Name,Values=fc-vpc" --query "Vpcs[0].VpcId" --output text
$pubA = aws ec2 describe-subnets --filters "Name=tag:Name,Values=fc-public-a" --query "Subnets[0].SubnetId" --output text
"$vpc $pubA"
```

## A. A role the server can wear (instance profile)
```powershell
aws iam create-role --role-name fc-ec2-ssm --assume-role-policy-document file://ec2-trust-policy.json --tags Key=project,Value=filthy-casual
aws iam attach-role-policy --role-name fc-ec2-ssm --policy-arn arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore
aws iam create-instance-profile --instance-profile-name fc-ec2-ssm
aws iam add-role-to-instance-profile --instance-profile-name fc-ec2-ssm --role-name fc-ec2-ssm
```

## B. A lab security group: HTTP from my IP only
```powershell
$myip = (curl.exe -s https://checkip.amazonaws.com).Trim()
$sgWeb = aws ec2 create-security-group --group-name fc-lab-web-sg --description "Lesson 6: HTTP from my IP only" --vpc-id $vpc --query GroupId --output text
aws ec2 authorize-security-group-ingress --group-id $sgWeb --protocol tcp --port 80 --cidr "$myip/32"
```

## C. Launch
```powershell
$i = aws ec2 run-instances `
  --image-id resolve:ssm:/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64 `
  --instance-type t3.micro --subnet-id $pubA --associate-public-ip-address `
  --security-group-ids $sgWeb --iam-instance-profile Name=fc-ec2-ssm `
  --metadata-options HttpTokens=required --user-data file://user-data.sh `
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=fc-lab-web},{Key=project,Value=filthy-casual}]' `
  --query "Instances[0].InstanceId" --output text
$i
aws ec2 wait instance-running --instance-ids $i
$ip = aws ec2 describe-instances --instance-ids $i --query "Reservations[0].Instances[0].PublicIpAddress" --output text
$ip
```

## D. Test
```powershell
curl.exe -s "http://$ip"      # after ~1-2 min: the lab page
```
Console → EC2 → Instances → fc-lab-web → **Connect** → **Session Manager** → Connect. In the shell:
`whoami`, `cat /etc/os-release | head -2`, `systemctl status nginx --no-pager`, `df -h /`.

Then prove the security group: `aws ec2 revoke-security-group-ingress --group-id $sgWeb --protocol tcp --port 80 --cidr "$myip/32"`
and `curl.exe -s -m 5 "http://$ip"` times out.

## E. Clean up (same day)
```powershell
aws ec2 terminate-instances --instance-ids $i
aws ec2 wait instance-terminated --instance-ids $i
aws ec2 delete-security-group --group-id $sgWeb
aws iam remove-role-from-instance-profile --instance-profile-name fc-ec2-ssm --role-name fc-ec2-ssm
aws iam delete-instance-profile --instance-profile-name fc-ec2-ssm
aws iam detach-role-policy --role-name fc-ec2-ssm --policy-arn arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore
aws iam delete-role --role-name fc-ec2-ssm
```
