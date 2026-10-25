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

Uses `restic` to Backblaze B2 (any restic backend works).

1. Create a private B2 bucket and an application key limited to it.
2. On the server: `sudo apt-get install -y restic`, then create `/srv/ariv24/app/.backup.env` (mode 600):
   ```bash
   RESTIC_REPOSITORY=b2:BUCKET_NAME:ariv24
   RESTIC_PASSWORD=long-random-string   # also store it in your password manager
   B2_ACCOUNT_ID=...
   B2_ACCOUNT_KEY=...
   ```
3. Initialise once: `set -a; source .backup.env; set +a; restic init`
4. Cron (`crontab -e` as `ariv24`):
   ```
   15 3 * * * /srv/ariv24/app/scripts/server/backup.sh >> /srv/ariv24/app/backup.log 2>&1
   ```
5. **Test a restore once** before real data exists: `scripts/server/restore.sh latest`

## 7. Monitoring and analytics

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
