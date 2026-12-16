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

## What broke / how I fixed it
| Problem | Cause | Fix |
|---|---|---|

## Resume line
