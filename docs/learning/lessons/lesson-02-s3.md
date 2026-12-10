# Lesson 2: S3 (Simple Storage Service)

**Date:** 2026-12-08 · **Cost:** ~$0.00 · **Lab files:** `infra/s3/lesson-02/`

## Goal
Build the kind of bucket FILTHY CASUAL will use for product images: private, encrypted and locked
down with a bucket policy. Prove that the internet can't read it, that a presigned URL can share one
image for 5 minutes, and that an explicit Deny in a bucket policy blocks even a full-access role.

## Concepts
- **Bucket:** a container in one region. Its name is globally unique because it is part of a URL.
- **Object:** a file plus its metadata, up to 5 TB. **Key** = its full name (`products/texture.png`).
  The `/` is a *prefix*, not a real folder.
- **S3 URI** `s3://bucket/key` (CLI) vs **URL** `https://bucket.s3.<region>.amazonaws.com/key` (web).
- **Durability:** 11 nines for Standard, because it keeps copies in at least 3 AZs.
- **Storage classes:**
  - Standard (~$0.023/GB-month) for files used often.
  - Standard-IA and One Zone-IA for files read rarely (cheaper storage, but a fee per read).
  - Glacier for archives.
  - Intelligent-Tiering moves objects between tiers automatically.
  - Lifecycle rules move or delete objects after N days.
- **Defaults on every new bucket:**
  - Block Public Access is on.
  - ACLs are disabled (Bucket owner enforced).
  - SSE-S3 encryption at rest is on.
  - SSE-C is blocked (since April 2026).
- **Access:** an identity policy or a bucket policy must Allow the action, and an explicit Deny in
  either one wins.
- **Presigned URL:** a time-limited link signed with my credentials for one action on one object.
  The bucket stays private.
- **Versioning:** keeps old versions so overwrites and deletes can be undone. Every version costs
  storage and must be deleted before the bucket can be.

## Lab
See `infra/s3/lesson-02/README.md` for the commands.
- A: create the bucket and read its defaults.
- B: upload, see a 403 from the public URL, then share with a presigned URL.
- C: add a bucket policy and get an explicit deny on delete.
- D: clean up.

**Part A results:** bucket created in us-east-2.
- Public access block: all 4 switches `true`.
- Ownership: `BucketOwnerEnforced` (ACLs off).
- Encryption: `AES256` (SSE-S3), with `SSE-C` listed under `BlockedEncryptionTypes`.

**Part B results:** uploaded `products/texture.png`. The plain URL is private (403). The presigned URL
opened the image in the browser. Its query string shows how it works:
- `X-Amz-Algorithm=AWS4-HMAC-SHA256` is Signature Version 4.
- `X-Amz-Credential` holds an `ASIA…` key ID (temporary), the date, the region and the service.
- `X-Amz-Expires` is the lifetime. `X-Amz-Security-Token` is the session token.
- `X-Amz-Signature` is the HMAC proof that the link wasn't changed.

**Part C results:** attached the bucket policy. `aws s3 rm` with my full-access role failed:
`not authorized to perform: s3:DeleteObject ... with an explicit deny in a resource-based policy`.
Compare this with Lesson 1, where the message was "no identity-based policy allows", an implicit deny.
An explicit Deny beats any Allow, even an admin's.

**Part D results:** deleted the bucket policy first (otherwise the Deny blocks the cleanup), then
`aws s3 rb --force` deleted the object and the bucket. `aws s3 ls` was empty, so nothing is left. $0 spent.

## Resume line
Built private, encrypted S3 storage with resource-based bucket policies (HTTPS-only, delete protection)
and time-limited presigned URLs for secure file sharing.

## What broke / how I fixed it
| Problem | Cause | Fix |
|---|---|---|
| `aws s3 mb` failed: "Unable to locate credentials" | `$env:AWS_PROFILE` was blank in this window, so the CLI looked at the empty default profile. (The login itself was still valid.) | Diagnosed with `$env:AWS_PROFILE` (blank) and `aws configure list`, then set `$env:AWS_PROFILE = "filthy-casual"` |
| `aws login --profile filthy casual` gave "Unknown options: casual" | A space split the name into two arguments | Names with no spaces, or copy/paste commands |
| `get-public-ownership-controls` gave "invalid choice" | Typo; the CLI suggested the right name | `get-bucket-ownership-controls`. Read the "Maybe you meant" hint |
