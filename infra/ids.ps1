# Loads the FILTHY CASUAL AWS resource IDs into this PowerShell window, looked up by their Name tags.
# Run it with a dot and a space in front, from the repo root:   . .\infra\ids.ps1
# (The leading dot "dot-sources" the script, so the variables stay in your window after it finishes.)

$vpc   = aws ec2 describe-vpcs --filters "Name=tag:Name,Values=fc-vpc" --query "Vpcs[0].VpcId" --output text
$pubA  = aws ec2 describe-subnets --filters "Name=tag:Name,Values=fc-public-a"  --query "Subnets[0].SubnetId" --output text
$pubB  = aws ec2 describe-subnets --filters "Name=tag:Name,Values=fc-public-b"  --query "Subnets[0].SubnetId" --output text
$privA = aws ec2 describe-subnets --filters "Name=tag:Name,Values=fc-private-a" --query "Subnets[0].SubnetId" --output text
$privB = aws ec2 describe-subnets --filters "Name=tag:Name,Values=fc-private-b" --query "Subnets[0].SubnetId" --output text
$sgAlb = aws ec2 describe-security-groups --filters "Name=vpc-id,Values=$vpc" "Name=group-name,Values=fc-alb-sg" --query "SecurityGroups[0].GroupId" --output text
$sgApp = aws ec2 describe-security-groups --filters "Name=vpc-id,Values=$vpc" "Name=group-name,Values=fc-app-sg" --query "SecurityGroups[0].GroupId" --output text
$sgDb  = aws ec2 describe-security-groups --filters "Name=vpc-id,Values=$vpc" "Name=group-name,Values=fc-db-sg"  --query "SecurityGroups[0].GroupId" --output text
$acct  = aws sts get-caller-identity --query Account --output text

[pscustomobject]@{ vpc=$vpc; pubA=$pubA; pubB=$pubB; privA=$privA; privB=$privB; sgAlb=$sgAlb; sgApp=$sgApp; sgDb=$sgDb } | Format-List
