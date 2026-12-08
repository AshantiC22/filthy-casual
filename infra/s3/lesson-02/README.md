# Lesson 2 lab: a private bucket for product images

Private, encrypted bucket; share one image with a presigned URL; protect images with an explicit Deny.
Cost: ~$0.00. Full notes: `docs/learning/lessons/lesson-02-s3.md`.

| File | What it is |
|---|---|
| `bucket-policy.template.json` | Resource policy: HTTPS only, and nobody may delete `products/*`. `BUCKET_NAME` is filled in locally. |
| `*.local.json` | Generated, gitignored. |

## Run (new PowerShell window, so AWS_PROFILE is set; from the repo root)

```powershell
git pull
cd infra\s3\lesson-02

# A. create the bucket and look at its security defaults
$bucket = "fc-lab-images-$(Get-Random -Maximum 99999999)"
$bucket   # write this name down
aws s3 mb "s3://$bucket" --region us-east-2
aws s3api get-public-access-block --bucket $bucket
aws s3api get-bucket-ownership-controls --bucket $bucket
aws s3api get-bucket-encryption --bucket $bucket

# B. upload, prove it's private, share it with a presigned URL
aws s3 cp ..\..\..\web\public\img\9870706837a97aa218bac3c6917546ad.png "s3://$bucket/products/texture.png"
aws s3 ls "s3://$bucket" --recursive
aws s3api head-object --bucket $bucket --key products/texture.png
curl.exe -s -o NUL -w "%{http_code}`n" "https://$bucket.s3.us-east-2.amazonaws.com/products/texture.png"   # 403
aws s3 presign "s3://$bucket/products/texture.png" --expires-in 300 --region us-east-2              # open in a browser

# C. bucket policy: explicit Deny beats your full-access role
(Get-Content bucket-policy.template.json) -replace 'BUCKET_NAME', $bucket | Set-Content bucket-policy.local.json
aws s3api put-bucket-policy --bucket $bucket --policy file://bucket-policy.local.json
aws s3 rm "s3://$bucket/products/texture.png"   # AccessDenied: explicit deny in a resource-based policy

# D. clean up (policy first, or the delete is still blocked)
aws s3api delete-bucket-policy --bucket $bucket
aws s3 rb "s3://$bucket" --force
```
