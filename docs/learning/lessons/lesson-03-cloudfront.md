# Lesson 3: CloudFront (CDN)

**Date:** 2026-12-10 · **Cost:** ~$0 (don't enable WAF protections) · **Lab files:** `infra/cloudfront/lesson-03/`

## Goal
Serve the storefront's showcase build from a private S3 bucket through CloudFront over HTTPS.

## Concepts
- **CDN:** copies of files cached at 600+ edge locations close to users.
- **Distribution:** the CloudFront setup, with a domain like `dXXXX.cloudfront.net`.
- **Origin:** where CloudFront fetches from (here, S3).
- **OAC:** CloudFront signs its requests to S3. The bucket policy allows only the
  `cloudfront.amazonaws.com` service principal, with `AWS:SourceArn` set to this distribution.
  The bucket stays private. OAC replaced OAI.
- **Cache behavior / TTL / Cache-Control:** hashed assets get `max-age=31536000, immutable`, and
  `index.html` gets `no-cache`.
- **x-cache:** Hit means the edge answered; Miss means it fetched from the origin.
- **Invalidation:** drops cached copies early. Only `/index.html` is needed (first 1,000 paths a month free).
- **SPA routing:** 403 and 404 → `/index.html` with status 200 (with OAC, a missing key returns 403).
- **Pricing:** pay-as-you-go, or flat-rate plans (Free, Pro, Business, Premium) with no overages.
  WAF protections cost money on pay-as-you-go.

## Lab
See `infra/cloudfront/lesson-03/README.md`. Results: B uploaded 126 objects, 6,588,745 bytes (~6.6 MB). C: distribution `fc-showcase` created in the console with S3 + OAC, no WAF.
Error pages 403/404 → /index.html (200), and default root object index.html.
D: `curl -I` of the CloudFront domain returned 200 with `Cache-Control: no-cache`, first
`X-Cache: Miss from cloudfront`, then `Hit from cloudfront`. The direct S3 URL returned 403, so the bucket is still private.
Deep link `/shop` loaded in the browser (the error-response fix works).
E: `create-invalidation --paths "/index.html"` returned an Id and `Status: InProgress`.
`CallerReference` is an idempotency token: the same request sent twice won't create two invalidations.
Lesson learned: the default root object is cached under `/`, separately from `/index.html`, so a real deploy
invalidates both: `--paths "/" "/index.html"`.
`get-invalidation --query Invalidation.Status` then returned `"Completed"`.
WAF check: `get-distribution-config --query DistributionConfig.WebACLId` returned `""`, so no WAF and no WAF charges.
The distribution and bucket stay up for Lesson 4 (custom domain).

## Interview questions
- **Host an SPA on AWS?** Private S3, CloudFront with OAC, error responses mapped to index.html, ACM for a custom domain.
- **Why not a public S3 website?** It's HTTP-only and needs a public bucket. CloudFront adds HTTPS, edge caching and Shield Standard.
- **OAC vs OAI?** OAC signs with SigV4, supports KMS and all regions, and is scoped with SourceArn.
- **Deploy without stale files?** Hashed long-cached assets, a no-cache index.html, then invalidate `/index.html`.
- **Deep link 403?** There's no such S3 key, and OAC returns 403. Fix with a custom error response.

## What broke / how I fixed it
| Problem | Cause | Fix |
|---|---|---|
| Invalidated `/index.html` only | The cached `/` (default root object) is a separate cache key | Invalidate both `/` and `/index.html` |
| `aws s3 ls"s3://..."` gave "invalid choice lss3://..." | Missing space, so `ls` and the URI merged into one word | Add the space. The error text showed the merged word |

## Resume line
Deployed a React storefront to AWS using a private S3 origin behind CloudFront (Origin Access Control),
with cache-control strategy for hashed assets, SPA routing via custom error responses, and targeted invalidations.
