# Lesson 8: Docker + ECR

## Goal
Package the Django API as a container image, run it locally (alone, then next to Postgres),
and push it to a private Amazon ECR repository that scans it for known vulnerabilities.

## Concepts
- **Image vs container:** the image is the packaged app (read-only, built once); a container is one running copy of it.
- **Dockerfile:** the recipe. Each instruction makes a **layer**; unchanged layers come from cache, so the order matters
  (copy `requirements.txt` and install before copying the code, or every code change reinstalls every package).
- **.dockerignore:** what never goes into the image (`.env` secrets, local database, caches).
- **Non-root user:** the app runs as `app` (uid 10001), so a bug in the app can't act as root inside the container.
- **Ports:** `EXPOSE` only documents; `-p 8000:8000` actually maps PC port → container port.
- **Configuration from environment variables:** the same image runs everywhere; only the `-e` values change (12-factor).
- **Docker networks:** containers on the same user network find each other by name (`fc-pg`) through Docker's built-in DNS.
- **ECR:** AWS's private image registry. Repositories hold images; **tags** name versions.
  **Immutable tags** mean a tag can never be overwritten. **Scan on push** checks OS packages for known CVEs.
  A **lifecycle policy** deletes old images automatically.
- **Tagging with the git commit:** the tag says exactly which code is inside. Avoid `latest` in production.

## Lab
See `infra/ecr/lesson-08/README.md`.

## Interview questions
- **Image vs container?** An image is the built package; a container is a running instance of it. Many containers can come from one image.
- **Why copy requirements.txt before the code?** Layer caching: dependencies rebuild only when requirements change.
- **Why not run as root in a container?** Defense in depth: if the app is exploited, the attacker doesn't get root inside the container.
- **How do you keep secrets out of an image?** `.dockerignore` for files, and pass secrets at run time (environment or a secrets manager), never `COPY` or `ENV` them.
- **Why immutable tags?** So a tag always means the same image; nobody can silently replace what production runs.
- **How does the container find the database?** By container name on a shared Docker network (built-in DNS), the same idea as an RDS endpoint name.

## Results
- **Build:** image `fc-api:dev` is 312 MB on disk (63.2 MB compressed content). A rebuild with no changes took 1.2 s, every step `CACHED`.
- **Run alone:** `GET /api/health` returned ok on port 8080 (8000 was taken by another container). `whoami` inside the container printed `app`, not root.
- **Run next to Postgres 18 on a Docker network:** 18 migrations applied, catalog seeded (2 products, 49 variants). `psql` showed Signature Tee 2600 and Signature Cutoff 2400 (prices in cents).
- **ECR:** private repo `filthy-casual/api` in us-east-2, scan on push, immutable tags, AES-256 encryption, lifecycle policy (untagged gone after 1 day, keep newest 10). Images tagged with the git short SHA.
- **Security scan, before and after adding `apt-get upgrade` to the Dockerfile:**

| Image tag | HIGH | MEDIUM | LOW | UNDEFINED |
|---|---|---|---|---|
| `13af319` (base image as shipped) | 17 | 12 | 3 | 6 |
| `3df2e04` (Debian security updates applied at build) | 5 | 3 | 0 | 6 |

The first scan's HIGH findings were in openssl (10), util-linux (4), glibc (2), shadow (1) and perl (1).
The 5 that remain have no Debian fix published yet. Decision: document them, check whether the app uses the package at runtime, and rebuild and rescan when Debian ships fixes.

**Triage routine I used:** severity first, then "is a fix available?" (if yes, rebuild with updates), then "does the app actually use this package at runtime?", then write the decision down.

## What broke / how I fixed it
| Problem | Cause | Fix |
|---|---|---|
| `docker` commands failed: engine not running | Docker Desktop wasn't started (`start docker` isn't a command) | `docker desktop start`, then `docker version` shows a Server section |
| `unknown shorthand flag 't'` | Typo: `docker bulid` | Spell it `build`; read the first word of the error |
| `port is already allocated` on 8000 | An old `helpdesk-api` container already held port 8000 | Map a different PC port: `-p 8080:8000`. Found it with `docker ps -a` |
| `name "fc-api" is already in use` | The failed run left a container in Created state | `docker rm fc-api`, then run again |
| Demo checkout setting ignored | Typo in the env var name: `DEMO_CHEKCOUT` | Env var names must match exactly; Django silently ignores unknown ones |
| `curl: Empty reply from server` | Sent the request before migrations, seed and gunicorn finished starting | Wait for `Booting worker` in `docker logs`. ECS will need a startup grace period too |
| `malformed HTTP Authorization header` on login | `docker login` without the registry address logs in to Docker Hub | Always pass the ECR registry: `docker login ... <acct>.dkr.ecr.us-east-2.amazonaws.com` |
| `The stub received bad data` on login | Windows Credential Manager can't store the long ECR token (size limit); Docker uses it even with no `credsStore` line | Install the Amazon ECR credential helper and point `credHelpers` at the registry in `~/.docker/config.json` |
| Helper never called, empty log | `config.json` had a literal `<acct>` placeholder instead of my account ID | Wrote `config.json` from PowerShell using `$repo`, so the real registry name goes in |
| `no basic auth credentials` on push | Credential helper 0.8.0 can't read `aws login` sessions | `aws configure export-credentials --format powershell \| Invoke-Expression` before pushing |
| `refreshed credentials are still expired` | The exported env vars expired, and env vars beat the profile | `Remove-Item Env:AWS_ACCESS_KEY_ID, Env:AWS_SECRET_ACCESS_KEY, Env:AWS_SESSION_TOKEN, Env:AWS_CREDENTIAL_EXPIRATION` after the push |
| `ScanNotFoundException` when reading the scan by tag | Docker Desktop pushed an image index plus an attestation; ECR scanned the child image, not the tagged index | Rebuild with `--provenance=false` so the tag points at one plain image |
| `ScanNotFoundException` right after pushing | Asked before the scan had started | `Start-Sleep 30`, then ask again (status COMPLETE) |
| `&& is not a valid statement separator` | Ran a Dockerfile `RUN` line in PowerShell | `RUN` lines belong in the Dockerfile; they run inside the build, not in my terminal |

## Resume line
Containerized a Django API with Docker (non-root user, cached layers, config from environment variables) and pushed it to a private Amazon ECR repository with scan on push, immutable git-SHA tags and a lifecycle policy. Read the vulnerability scan and cut HIGH-severity findings from 17 to 5 by applying OS security updates at build time.
