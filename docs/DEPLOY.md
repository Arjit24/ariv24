# Deploy runbook

Ariv24 is its own Docker Compose project at `/srv/ariv24/app` on the shared Netcup VPS (Debian 13).
It has **no Caddy and no published web port**: the shared Caddy in `/srv/proxy` (the only thing on
80/443, automatic Let's Encrypt) forwards `ariv24.com` to `ariv24-web:8000` over the external Docker
network `proxy`. Postgres 16 has its own container, published only on `127.0.0.1:5434`.
`xrefcodes.com` is a separate project on the same server; this one serves only `ariv24.com`.

The server is already hardened (key-only SSH, ufw 22/80/443), so `scripts/server/harden.sh` is not
needed here. Full server rules: `deploy/server/README.md` in the XrefCodes repo.

Keep this a plain Compose project so it can move into Coolify unchanged (Coolify replaces the shared Caddy).

## 1. Before the server is ready

CI (lint, migrations check, tests) runs on every push. The deploy job stays off until
`DEPLOY_ENABLED` is set (step 5).

## 2. Server user and code

As root/sudo on the server, create a dedicated user (like `xref` for XrefCodes) and the directory:

```bash
sudo useradd -m -s /bin/bash -G docker ariv24
sudo install -d -o ariv24 -g ariv24 /srv/ariv24
sudo -u ariv24 install -d -m 700 /home/ariv24/.ssh   # add your key and the CI key to authorized_keys
```

As `ariv24`, add a read-only GitHub deploy key and clone:

```bash
ssh-keygen -t ed25519 -f ~/.ssh/github_deploy -N "" -C "ariv24-server"
cat ~/.ssh/github_deploy.pub
printf 'Host github.com\n  IdentityFile ~/.ssh/github_deploy\n  IdentitiesOnly yes\n' >> ~/.ssh/config
```

Add the key at GitHub → `Arjit24/ariv24` → Settings → Deploy keys (read-only). Then:

```bash
git clone git@github.com:Arjit24/ariv24.git /srv/ariv24/app
cd /srv/ariv24/app
cp .env.prod.example .env    # fill in DJANGO_SECRET_KEY, POSTGRES_PASSWORD, DATABASE_URL
chmod 600 .env
```

Outgoing email (when added) must use Brevo on port 2525; netcup blocks 587.

## 3. DNS

At Cloudflare, **DNS only** (proxy off): `A ariv24.com` and `A www.ariv24.com` → server IPv4.
Wait until `dig +short ariv24.com` returns it.

## 4. First start and Caddy

```bash
docker network inspect proxy >/dev/null   # exists already (shared Caddy created it)
cd /srv/ariv24/app
docker compose up -d --build
docker compose exec -T web python manage.py migrate --noinput
docker compose exec web python manage.py createsuperuser
```

Then add the contents of `deploy/server/ariv24.caddy` to `/srv/proxy/Caddyfile` and reload Caddy
(`docker exec <caddy-container> caddy reload --config /etc/caddy/Caddyfile`), and check
`curl -fsS https://ariv24.com/healthz`.

## 5. Auto-deploy from GitHub Actions

On push to `main`, `.github/workflows/deploy.yml` runs the tests, then SSHes in and runs
`git pull`, `docker compose up -d --build`, `migrate`, and checks `/healthz`.

1. Create a CI-only key on your Mac and allow it for the `ariv24` user:
   ```bash
   ssh-keygen -t ed25519 -f ~/.ssh/ariv24_ci -N "" -C "github-actions"
   ssh-copy-id -i ~/.ssh/ariv24_ci.pub ariv24@SERVER_IP
   ```
2. GitHub → repo Settings → Environments → `production`, secrets:
   `DEPLOY_HOST` (server IP), `DEPLOY_USER` (`ariv24`), `DEPLOY_SSH_KEY` (private CI key),
   `DEPLOY_KNOWN_HOSTS` (`ssh-keyscan -t ed25519 SERVER_IP`).
3. Settings → Variables → Actions: `DEPLOY_ENABLED` = `true`.

## 6. Backups (nightly, off-server)

`scripts/server/backup.sh` dumps Postgres every night and sends it with `restic` (encrypted) to a
Cloudflare R2 bucket. restic keeps 7 daily, 4 weekly and 6 monthly snapshots and prunes the rest itself.

### 6.1 Cloudflare R2 (in the dashboard)

1. **R2 → Create bucket**, e.g. `ariv24-backups`. Location: Automatic. Storage class: Standard.
2. **Bucket → Settings → Object lifecycle rules:** keep only the default "Abort incomplete multipart
   uploads after 7 days". Do **not** add "Delete uploaded objects after" (it would break the restic
   repository) or "Transition to Infrequent Access" (restic reads data back when it prunes and restores).
3. **R2 → Manage R2 API Tokens → Create API token:** permission **Object Read & Write**, **Apply to
   specific buckets only** → the backup bucket, TTL Forever. Copy the **Access Key ID** and **Secret
   Access Key** into your password manager (they are shown once).
4. Note your **account ID** (R2 overview sidebar, or the bucket's S3 API URL
   `https://<ACCOUNT_ID>.r2.cloudflarestorage.com`).

### 6.2 On the server

Install restic (as `deploy`, it needs sudo), then switch to `ariv24`:

```bash
sudo apt-get install -y restic
sudo -iu ariv24
cd /srv/ariv24/app
```

Create `.backup.env` (it does not exist until you make it; git and Docker ignore it). This writes the
file with a new random restic password; replace the four `YOUR_...` values:

```bash
umask 077
cat > .backup.env <<EOF
RESTIC_REPOSITORY=s3:https://YOUR_ACCOUNT_ID.r2.cloudflarestorage.com/YOUR_BUCKET_NAME/ariv24
RESTIC_PASSWORD=$(openssl rand -hex 32)
AWS_ACCESS_KEY_ID=YOUR_ACCESS_KEY_ID
AWS_SECRET_ACCESS_KEY=YOUR_SECRET_ACCESS_KEY
AWS_DEFAULT_REGION=auto
EOF
chmod 600 .backup.env
```

Fill in the placeholders with `nano .backup.env`, then copy `RESTIC_PASSWORD` into your password
manager: without it the backups cannot be restored.

```bash
grep RESTIC_PASSWORD .backup.env
```

### 6.3 First backup, schedule, restore test

```bash
set -a; source .backup.env; set +a
restic init                       # once: creates the encrypted repository in the bucket
./scripts/server/backup.sh        # first backup by hand
restic snapshots                  # should list one snapshot tagged "postgres"
```

Schedule it nightly at 03:15 (as `ariv24`):

```bash
(crontab -l 2>/dev/null; echo '15 3 * * * /srv/ariv24/app/scripts/server/backup.sh >> /srv/ariv24/app/backup.log 2>&1') | crontab -
crontab -l
```

**Test a restore once** while the database has nothing worth keeping (it overwrites the database and
asks for confirmation):

```bash
./scripts/server/restore.sh latest
```

Check later runs with `tail backup.log` and `restic snapshots`.

## 7. Email: contact@ariv24.com and the contact form

Two separate jobs: **receiving** mail sent to `contact@ariv24.com`, and **sending** the contact form's
messages from the server. The form emails each message to `CONTACT_TO_EMAIL` (default
`arjit.24@gmail.com`) with the visitor's address as Reply-To, and stores nothing. Until `EMAIL_HOST` is
set, the contact page shows only the email address.

### 7.1 Receive: forward contact@ariv24.com to Gmail (Cloudflare Email Routing)

1. Cloudflare dashboard → ariv24.com → **Email → Email Routing** → Get started.
2. Add the destination `arjit.24@gmail.com` and click the link in the verification email.
3. Create the address `contact` → send to `arjit.24@gmail.com`.
4. Let Cloudflare add its MX and SPF records when it asks (the domain has no other mail).

### 7.2 Send: an SMTP relay for the form (Resend)

Any SMTP provider works; Resend's free plan (3,000 emails a month) is enough.

1. Sign up at resend.com → **Domains → Add domain** `ariv24.com`.
2. Add the DNS records it lists at Cloudflare, **DNS only**. They go on `send.ariv24.com` and
   `resend._domainkey`, so they don't clash with the Email Routing records. Wait until Resend shows
   the domain as verified.
3. **API Keys → Create** with "Sending access" for `ariv24.com`. Copy the key.
4. On the server, as `ariv24`, add to `/srv/ariv24/app/.env`:

   ```bash
   EMAIL_HOST=smtp.resend.com
   EMAIL_PORT=587
   EMAIL_HOST_USER=resend
   EMAIL_HOST_PASSWORD=re_...            # the API key
   DEFAULT_FROM_EMAIL=Ariv24 <contact@ariv24.com>
   CONTACT_TO_EMAIL=arjit.24@gmail.com
   ```

5. `docker compose up -d --force-recreate web` to restart with the new settings, then send yourself a message from
   https://ariv24.com/contact/. If it fails, `docker compose logs web | grep "Contact email"` shows
   the error type (never the message text).

## 8. Monitoring and analytics

- Uptime: UptimeRobot or Better Stack (free) → keyword check on `https://ariv24.com/healthz` expecting `ok`.
- Analytics: Umami or Plausible (privacy-friendly; never capture user-entered content). Decide later.

## Everyday commands (on the server)

```bash
cd /srv/ariv24/app
docker compose ps
docker compose logs -f web
docker compose exec web python manage.py shell
docker compose restart web
```
