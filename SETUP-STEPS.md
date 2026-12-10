# Three setup steps for Ryan (Dec 10, 2026)

The keys below are **public** keys. They are safe to copy and paste. The private halves never leave the Mac.

## 1. Server: DigitalOcean Basic Droplet, $12 a month

1. Sign up or log in: https://cloud.digitalocean.com/droplets/new
2. Choose:
   - Region: **Frankfurt** (or Amsterdam)
   - Image: **Ubuntu 24.04 LTS**
   - Size: **Basic → Regular → 2 GB RAM / 1 vCPU / 50 GB SSD ($12/mo)**
   - Authentication: **SSH Key → New SSH Key**, paste this, and name it `claude-aramo`:

     ```
     ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIHxm8Nq9PYDwQJ1qcr2kGTK9CjmhIucownEVNtkeeDpm claude-aramo-aramo_server
     ```
   - Backups: optional (+20%, $2.40/mo). Claude will also keep its own nightly copy.
   - Hostname: `aramo-collector`
3. Create it, then send Claude the droplet's **IPv4 address**.

## 2. Cloudflare connector

1. In the Claude desktop app: **Settings → Connectors → Add custom connector**.
2. Name: `Cloudflare`. URL: `https://mcp.cloudflare.com/mcp`
3. Sign in to Cloudflare when asked. On the permissions screen, Workers, D1 and Workers logs are enough.
4. Tell Claude when it's done. A new Code session may be needed before the tools appear.

## 3. GitHub: one private repository with a key that can only reach that repository

1. Create the repo: https://github.com/new
   - Name: `aramo-market`. Visibility: **Private**. Leave README, .gitignore and license **unticked**.
2. In the new repo: **Settings → Deploy keys → Add deploy key**
   - Title: `claude-aramo-mac`
   - Key:

     ```
     ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIN9bbfcSlMcWKCywz386dTkeKgIGqsABsYp0qSUaq/W6 claude-aramo-aramo_github
     ```
   - Tick **Allow write access**, then **Add key**.
3. Send Claude your GitHub username (Claude needs it for the repo address).
