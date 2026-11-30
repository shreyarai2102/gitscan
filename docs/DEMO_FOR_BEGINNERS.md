# GitScan Demo Guide for Beginners

This is the shortest possible guide to showing GitScan to someone else.
You do not need to understand how it works. Just follow the steps in order.

There are two ways to show the app:

- **Way A (recommended):** the real website on the internet. Use this if the
  internet is working.
- **Way B (backup):** the app running only on your laptop. Use this if the
  website fails on the day of the demo.

Both ways do exactly the same thing: you paste a GitHub link, press a button,
and wait a few minutes to see a report.

---

## Before you start (do this once)

You need Docker Desktop installed and running.

1. Open Docker Desktop. Wait until it says **Running** (the little whale icon
   stops spinning).
2. Open PowerShell and go to the project folder:

   ```powershell
   cd "D:\Shreya Rai\proj\gitscan"
   ```

3. Check Docker is working:

   ```powershell
   docker --version
   ```

   You should see something like `Docker version 29.9.3`. If you get an error,
   open Docker Desktop and try again.

### Which database should I use?

The website and the helper both read one setting called `DATABASE_URL` from the
`.env` file in the project folder. It is the only database setting you need.

- For **Way A** (the website), `DATABASE_URL` should be the Supabase pooler
  link. Your current `.env` already has this.
- For **Way B** (local only), `DATABASE_URL` should point at the local `db`
  container. If you do not have a `.env` file yet, copy `.env.example` to
  `.env` — the default already points at the local database.

If you change `DATABASE_URL`, recreate the containers with:

```powershell
docker compose up -d --force-recreate
```

---

## Way A — demo using the website (recommended)

### Step 1: Start the helper on your laptop

The website can receive requests, but a program on your laptop does the actual
scanning. It must be running.

Paste these two lines into PowerShell:

```powershell
docker compose -f docker-compose.worker.yml up -d
docker compose -f docker-compose.worker.yml ps
```

You want to see the word **healthy** next to `gitscan-worker`. If it says
`unhealthy` or you see nothing, wait 30 seconds and run the `ps` line again.

To check what it is doing:

```powershell
docker logs --tail 10 gitscan-worker
```

The last line should say `GitScan worker started`. That means it is ready.
This helper reads the same `DATABASE_URL` from `.env` as the website, so leave
it set to the Supabase pooler link for Way A.

> Keep this container running during the whole demo. If you close Docker or
> put your laptop to sleep, scans stop.

### Step 2: Wake up the website

The website is free, so it goes to sleep when nobody uses it. The first click
can take about one minute. Open these links in your browser first to wake it:

```
https://gitscan-api.onrender.com/health
https://gitscan.vercel.app
```

The first link should show `{"status":"ok"}`. The second should show the
GitScan page. If the page takes a while, just wait — it is waking up.

### Step 3: Do a practice run

Before the judges arrive, try one analysis yourself:

1. Go to **https://gitscan.vercel.app**
2. Paste this link into the box:
   `https://github.com/pallets/itsdangerous`
3. Click **Analyze Repository**
4. Wait 2–5 minutes. You will see text like `metadata (10%)` changing.
5. When it reaches `complete (100%)`, scores and charts appear.

If that works, you are ready.

### Step 4: The actual demo

1. Open **https://gitscan.vercel.app** (this exact address).
2. Ask a judge for a GitHub repository link, or use a small public Python
   repository.
3. Paste it in and click **Analyze Repository**.
4. Talk while it runs: explain that it collects repository information and
   then runs security scanners.
5. Show the final score, the charts, and the security findings.

---

## Way B — backup demo on your laptop only

Use this if the website is down or the internet is not working.

### Step 1: Point the app at the local database

Open `.env` in Notepad and make sure it contains this line:

```env
DATABASE_URL=postgresql+psycopg://gitscan:${LOCAL_DB_PASSWORD:-gitscan}@db:5432/gitscan
```

Use the same password as `LOCAL_DB_PASSWORD`. If you do not have a `.env` file,
copy `.env.example` to `.env` first; its default already uses the local `db`.

If you changed `DATABASE_URL`, recreate the containers:

```powershell
docker compose up -d --force-recreate
```

### Step 2: Start the local app

```powershell
docker compose up -d
docker compose ps
```

Wait until all three containers say **healthy**: `db`, `backend`, `frontend`.

### Step 3: Open the local website

```
http://localhost:8080
```

This looks exactly like the real website. Use it the same way: paste a GitHub
link, press **Analyze Repository**, and wait for the report.

If there is no internet, use this link:

```text
https://github.com/octocat/Hello-World
```

The local stack automatically falls back to bundled sample data for that
repository and shows an **Offline demo** banner. Other repositories still need
internet access.

To stop the local app later:

```powershell
docker compose down
```

This does not delete your data. To delete everything and start fresh, use
`docker compose down -v` instead.

---

## If something goes wrong

| What you see | What to do |
|---|---|
| Website says "backend offline" or "waking up" | Wait about one minute and refresh the page. The free server is waking up. |
| Progress stays at `queued` and nothing happens | The helper on your laptop is not running. Run Step 1 of Way A again. |
| "Another analysis is already running" | Wait for the current scan to finish, then try again. |
| A scan takes a very long time | Use a smaller repository. Big repositories are slow. |
| The website looks old or says "RunPod" | You opened a preview link. Use exactly `https://gitscan.vercel.app`. |
| "Offline demo data is not available for this repository" | Use `https://github.com/octocat/Hello-World`, the repository bundled with the offline demo. |
| Nothing works at all | Switch to Way B and demo from `http://localhost:8080`. |
| Local app opens but jobs fail or `/ready` shows 503 | `DATABASE_URL` in `.env` is not the local `db` link. Set it to `postgresql+psycopg://gitscan:${LOCAL_DB_PASSWORD:-gitscan}@db:5432/gitscan` and run `docker compose up -d --force-recreate`. |

---

## Cheat sheet (copy these in order before a demo)

```powershell
cd "D:\Shreya Rai\proj\gitscan"
docker compose -f docker-compose.worker.yml up -d
docker compose -f docker-compose.worker.yml ps
docker logs --tail 10 gitscan-worker
```

Then open **https://gitscan.vercel.app** in your browser and run one practice
analysis with `https://github.com/pallets/itsdangerous`.

For the local backup (Way B), first set `DATABASE_URL` in `.env` to the local
`db` link shown in Step 1 of Way B, then run:

```powershell
docker compose up -d --force-recreate
docker compose ps
```

Open **http://localhost:8080** and run the same practice analysis.

That is all. Good luck!
