# Lesson 3 lab: the storefront on S3 + CloudFront

Serves the showcase build (same demo as GitHub Pages: no API, no payments) from a **private** bucket,
through CloudFront, over HTTPS. Full notes: `docs/learning/lessons/lesson-03-cloudfront.md`.

```
browser ──HTTPS──> CloudFront edge (cache) ──signed by OAC──> private S3 bucket
                     └─ cache hit: answered at the edge, S3 never sees it
```

## A. Build the site (PowerShell, repo root)
```powershell
git pull
cd web
npm install
npm run build:showcase      # -> web\dist-showcase (base "/", demo stamp, noindex)
```

## B. Private bucket + upload with cache headers
```powershell
$site = "fc-site-$(Get-Random -Maximum 99999999)"
$site   # write it down
aws s3 mb "s3://$site" --region us-east-2
aws s3 sync dist-showcase "s3://$site" --delete --exclude index.html --cache-control "public,max-age=31536000,immutable"
aws s3 cp dist-showcase\index.html "s3://$site/index.html" --cache-control "no-cache"
aws s3 ls "s3://$site" --recursive --summarize | Select-Object -Last 2
```

## C. Create the distribution (console)
CloudFront → Create distribution. Pick the S3 bucket as origin with **Origin Access Control** and let the
console update the bucket policy. Default root object `index.html`. **Do not enable** paid WAF security
protections. Then Error pages: 403 and 404 → `/index.html`, response code 200 (React handles routes).

## D. Test
```powershell
$cf = "dXXXXXXXX.cloudfront.net"   # your distribution domain
curl.exe -sI "https://$cf/" | Select-String "HTTP/|x-cache|cache-control"
curl.exe -sI "https://$cf/" | Select-String "HTTP/|x-cache"           # 2nd time: Hit from cloudfront
curl.exe -s -o NUL -w "%{http_code}`n" "https://$site.s3.us-east-2.amazonaws.com/index.html"   # 403
```

## E. Deploy a change = sync + invalidate
```powershell
aws cloudfront create-invalidation --distribution-id EXXXXXXXXXXXX --paths "/" "/index.html"
# "/" (default root object) is cached separately from "/index.html", so invalidate both
```

## F. Clean up (when done with Lesson 4)
Disable the distribution, wait for "Deployed", delete it, then `aws s3 rb "s3://$site" --force`.
