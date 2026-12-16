# Lesson 8: Docker + ECR

Run these from the repo root in PowerShell unless a step says otherwise.

## 0. Check Docker
```powershell
docker version
```
Both a Client and a Server section must print. No Server section = Docker Desktop isn't running.

## A. Build the image
```powershell
docker build --provenance=false -t fc-api:dev ./api
docker images fc-api
docker history fc-api:dev
```

`--provenance=false`: Docker Desktop otherwise wraps the image in an index with an attestation, which ECR basic
scanning can't scan and which leaves untagged pieces in the repository.

## B. Run it alone (SQLite inside the container)
```powershell
docker run -d --name fc-api -p 8000:8000 `
  -e DJANGO_DEBUG=0 -e DJANGO_SECRET_KEY=local-test -e SECURE_SSL_REDIRECT=0 -e DEMO_CHECKOUT=1 `
  fc-api:dev
docker ps
docker logs fc-api
curl.exe http://localhost:8000/api/health
docker exec fc-api whoami
docker rm -f fc-api
```

## C. Run it with Postgres (two containers on one network)
```powershell
docker network create fc-net
docker run -d --name fc-pg --network fc-net -e POSTGRES_PASSWORD=localdev postgres:18
docker run -d --name fc-api --network fc-net -p 8000:8000 `
  -e DJANGO_DEBUG=0 -e DJANGO_SECRET_KEY=local-test -e SECURE_SSL_REDIRECT=0 -e DEMO_CHECKOUT=1 `
  -e DATABASE_URL=postgres://postgres:localdev@fc-pg:5432/postgres `
  fc-api:dev
docker logs fc-api
curl.exe http://localhost:8000/api/products
docker exec fc-pg psql -U postgres -c "select name, price_cents from shop_product;"
docker rm -f fc-api fc-pg
docker network rm fc-net
```
`localdev` is a throwaway password for a database that only exists on this PC.

## D. Create the ECR repository
```powershell
. .\infra\ids.ps1
$repo = aws ecr create-repository --repository-name filthy-casual/api `
  --image-scanning-configuration scanOnPush=true `
  --image-tag-mutability IMMUTABLE `
  --encryption-configuration encryptionType=AES256 `
  --tags Key=project,Value=filthy-casual `
  --query "repository.repositoryUri" --output text
$repo
aws ecr put-lifecycle-policy --repository-name filthy-casual/api `
  --lifecycle-policy-text file://infra/ecr/lesson-08/lifecycle-policy.json --query "repositoryName"
```
Lost `$repo` in a new terminal:
```powershell
$repo = aws ecr describe-repositories --repository-names filthy-casual/api --query "repositories[0].repositoryUri" --output text
```

## E. One-time setup on Windows: the ECR credential helper, then tag and push
`docker login` to ECR fails on Windows with "The stub received bad data": the ECR token is too long for
Windows Credential Manager. Use AWS's credential helper instead (once per PC; covers every repo in this account and region).

1. Download `windows-amd64/docker-credential-ecr-login.exe` from
   https://github.com/awslabs/amazon-ecr-credential-helper/releases
2. Put it on PATH, then open a new terminal:
```powershell
New-Item -ItemType Directory -Force $HOME\bin
Move-Item $HOME\Downloads\docker-credential-ecr-login.exe $HOME\bin\
$u = [Environment]::GetEnvironmentVariable("Path","User")
[Environment]::SetEnvironmentVariable("Path", "$u;$HOME\bin", "User")
docker-credential-ecr-login version
```
3. Point Docker at it for this registry (writes the file, no typing):
```powershell
$repo = aws ecr describe-repositories --repository-names filthy-casual/api --query "repositories[0].repositoryUri" --output text
$registry = $repo.Split('/')[0]
$json = @"
{
  "auths": {},
  "currentContext": "desktop-linux",
  "credHelpers": { "$registry": "ecr-login" }
}
"@
[IO.File]::WriteAllText("$env:USERPROFILE\.docker\config.json", $json)
```
4. Every push after that (no `docker login`):
```powershell
aws configure export-credentials --format powershell | Invoke-Expression   # helper 0.8.0 can't read `aws login` sessions directly
$tag = git rev-parse --short HEAD
docker tag fc-api:dev "${repo}:$tag"
docker push "${repo}:$tag"
```

## F. Read the scan
```powershell
aws ecr wait image-scan-complete --repository-name filthy-casual/api --image-id imageTag=$tag
aws ecr describe-image-scan-findings --repository-name filthy-casual/api --image-id imageTag=$tag `
  --query "imageScanFindings.findingSeverityCounts"
aws ecr describe-images --repository-name filthy-casual/api `
  --query "imageDetails[].{tag:imageTags[0],MB:imageSizeInBytes,pushed:imagePushedAt}" --output table
```

## Cleanup
Nothing to stop: ECR only bills storage (about $0.10 per GB-month; this image is about 0.1 GB compressed).
Keep the repository for Lesson 9. Free local disk with `docker system prune` (asks first).
