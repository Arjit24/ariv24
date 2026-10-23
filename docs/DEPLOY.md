# Deploy runbook

Production runs `docker-compose.yml` (gunicorn + Postgres 16 + Caddy) on a Netcup VPS at `/srv/ariv24`.
Caddy gets HTTPS certificates automatically once DNS points at the server.

## 1. Before the server exists

Nothing to do. CI (lint, migrations check, tests) runs on every push. The deploy job stays off until
`DEPLOY_ENABLED` is set (step 5).

## 2. Provision and harden the server

1. Order the VPS with **Debian 12** or **Ubuntu 24.04**. Note its IPv4 (and IPv6 if any).
2. On your Mac, create an SSH key for yourself if you don't have one:
   ```bash
   ssh-keygen -t ed25519 -C "arjit@mac"
   ```
3. Copy the hardening script up and run it as root. Keep this root session open until step 4 works.
   ```bash
   scp scripts/server/harden.sh root@SERVER_IP:/root/
   ssh root@SERVER_IP "bash /root/harden.sh deploy '$(cat ~/.ssh/id_ed25519.pub)'"
   ```
   The `$(cat …)` expands on your Mac, so your public key is passed to the script.
4. In a **new** terminal, confirm you can log in: `ssh deploy@SERVER_IP`. Only then close the root
   session (root and password login are now disabled).

The script: creates the `deploy` user (sudo + docker), key-only SSH, ufw (22, 80, 443), fail2ban,
unattended-upgrades, Docker Engine + compose plugin, and `/srv/ariv24`.

## 3. Get the code on the server

The repo is private, so the server needs a read-only **deploy key**:

```bash
# on the server, as deploy
ssh-keygen -t ed25519 -f ~/.ssh/github_deploy -N "" -C "ariv24-server"
cat ~/.ssh/github_deploy.pub
printf 'Host github.com\n  IdentityFile ~/.ssh/github_deploy\n  IdentitiesOnly yes\n' >> ~/.ssh/config
```

Add the printed key at GitHub → `Arjit24/ariv24` → Settings → Deploy keys (read-only). Then:

```bash
git clone git@github.com:Arjit24/ariv24.git /srv/ariv24
cd /srv/ariv24
cp .env.prod.example .env    # fill in DJANGO_SECRET_KEY, POSTGRES_PASSWORD, DATABASE_URL
chmod 600 .env
```

## 4. DNS and first start

At the DNS provider, create (TTL 300 while setting up):

| Type | Name | Value |
|---|---|---|
| A | `ariv24.com` | SERVER_IPv4 |
| A | `www.ariv24.com` | SERVER_IPv4 |
| A | `xrefcodes.com` | SERVER_IPv4 |
| A | `www.xrefcodes.com` | SERVER_IPv4 |
| AAAA | same four names | SERVER_IPv6 (only if the server has one) |

Wait until `dig +short ariv24.com` returns the server IP, then:

```bash
cd /srv/ariv24
docker compose up -d --build
docker compose exec -T web python manage.py migrate --noinput
docker compose exec web python manage.py createsuperuser
curl -fsS https://ariv24.com/healthz && curl -fsS https://xrefcodes.com/healthz
```

If Cloudflare is added later: proxy on, SSL mode **Full (strict)**.

## 5. Auto-deploy from GitHub Actions

On push to `main`, `.github/workflows/deploy.yml` runs the tests, then SSHes in and runs
`git pull`, `docker compose up -d --build`, `migrate`, and checks `/healthz` on both domains.

1. Create a key just for CI (on your Mac), and allow it on the server:
   ```bash
   ssh-keygen -t ed25519 -f ~/.ssh/ariv24_ci -N "" -C "github-actions"
   ssh-copy-id -i ~/.ssh/ariv24_ci.pub deploy@SERVER_IP
   ```
2. GitHub → repo Settings → Environments → create `production`. Add secrets:
   - `DEPLOY_HOST` = server IP or hostname
   - `DEPLOY_USER` = `deploy`
   - `DEPLOY_SSH_KEY` = contents of `~/.ssh/ariv24_ci` (private key)
   - `DEPLOY_KNOWN_HOSTS` = output of `ssh-keyscan -t ed25519 SERVER_IP`
3. Settings → Variables → Actions: add `DEPLOY_ENABLED` = `true`.

## 6. Backups (nightly, off-server)

Uses `restic` to Backblaze B2 (any restic backend works).

1. Create a B2 bucket (private) and an application key limited to it.
2. On the server: `sudo apt-get install -y restic`, then create `/srv/ariv24/.backup.env` (mode 600):
   ```bash
   RESTIC_REPOSITORY=b2:BUCKET_NAME:ariv24
   RESTIC_PASSWORD=long-random-string   # store it in your password manager too
   B2_ACCOUNT_ID=...
   B2_ACCOUNT_KEY=...
   ```
3. Initialise once: `set -a; source .backup.env; set +a; restic init`
4. Cron (`crontab -e` as deploy):
   ```
   15 3 * * * /srv/ariv24/scripts/server/backup.sh >> /srv/ariv24/backup.log 2>&1
   ```
5. **Test a restore once** (on a throwaway database or right after setup, before real data exists):
   `scripts/server/restore.sh latest`

## 7. Monitoring and analytics

- Uptime: UptimeRobot or Better Stack (free) → keyword check on `https://ariv24.com/healthz` and
  `https://xrefcodes.com/healthz` expecting `ok`.
- Analytics: Umami or Plausible (privacy-friendly; never capture user-entered content). Decide later.

## Everyday commands (on the server)

```bash
cd /srv/ariv24
docker compose ps
docker compose logs -f web
docker compose exec web python manage.py shell
docker compose restart web
```
