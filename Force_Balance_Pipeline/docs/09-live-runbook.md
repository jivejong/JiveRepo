# 09 — Live start and stop runbook

The live system is off by default and runs only for a live demonstration (`R-077`, `R-078`, `R-079`). Committed job definitions default to `pause_status: PAUSED`. Run desktop commands from `Force_Balance_Pipeline\` in a non-elevated PowerShell unless a step is marked **(Pi, SSH)**.

For initial setup, firewall rules, broker password setup, and full rotation background, see [doc 05 — Platform setup](05-platform-setup.md). Never paste tokens, secrets, or keys into terminal history, logs, or tracked files.

## Starting the live system

Follow Steps 1–9 in order. Do **not** start any component until Steps 1–3 all pass.

### Pre-checks (before starting any component)

1. **Step 1 — Check the Databricks personal access token (`DATABRICKS_TOKEN` in `.env.agent`, `.env.serving`, and `.env`).**
   Run read-only Jobs API checks (0 warehouse compute) for both runtime env files, plus a CLI auth check:
   ```powershell
   edge\.venv\Scripts\python.exe -c "from agent import config; from agent.jobs import latest_successful_run as f; print(f(config.load_env(), config.JOB1_ID))"
   serving\.venv\Scripts\python.exe -c "from serving import config; from agent.jobs import latest_successful_run as f; print(f(config.load_env(), 692051683030737))"
   databricks auth describe
   ```
   Both Python commands must print Job 1's latest successful run ID and end time without HTTP 401/403, and `databricks auth describe` must succeed against the workspace.
   - **Corrective action if failed:** Generate a new PAT in Databricks (**Settings > Developer > Access tokens**), replace `DATABRICKS_TOKEN` in `.env.agent`, `.env.serving`, and `.env` (and update your Databricks CLI profile if separate), re-run all three checks until they pass, then revoke the old token ([doc 05 — Credential rotation](05-platform-setup.md#credential-rotation)).

2. **Step 2 — Check the bridge OAuth secret (`BRIDGE_DATABRICKS_CLIENT_SECRET` in `.env.bridge`).**
   Run the bridge's workspace permission check:
   ```powershell
   edge\.venv\Scripts\python.exe ingest\workspace_check.py
   ```
   Expect `0` `[FAIL]` lines: `files`-scoped token exchange succeeds, `_connectivity_check/` upload/delete succeeds, and non-files API calls are denied.
   - **Corrective action if failed:** Stop — do **not** start the bridge or the probe, because an expired OAuth secret causes uploads to be dead-lettered locally with no replay tool. Generate a new **`files`-scoped** secret on the `force-bridge` service principal, replace `BRIDGE_DATABRICKS_CLIENT_SECRET` in `.env.bridge`, re-run `ingest\workspace_check.py` until it reports `0` failures, then delete the old secret ([doc 05 — Credential rotation](05-platform-setup.md#credential-rotation)).

3. **Step 3 — Check the Gemini API key (`GEMINI_API_KEY` in `.env.agent` and `.env.intake`).**
   Send one minimal probe request per env file through `ingest/bridge/gemini_http.py:post_generate_content` (sends the project User-Agent):
   ```powershell
   edge\.venv\Scripts\python.exe -c "import sys; sys.path.insert(0, 'ingest/bridge'); import gemini_http; from agent import config as ac; from intake import intake_core as ic; payload = b'{\"contents\":[{\"parts\":[{\"text\":\"ping\"}]}]}'; [print(name, gemini_http.post_generate_content(env['INFERENCE_MODEL'], env['GEMINI_API_KEY'], payload, timeout=30)[0]) for name, env in (('agent', ac.load_env()), ('intake', ic.load_env('.env.intake')))]"
   ```
   Expect HTTP `200` for both `agent` and `intake`.
   - **Corrective action if failed:** Create or obtain a valid Google AI Studio API key, update `GEMINI_API_KEY` in `.env.agent` and `.env.intake` (keeping only each file's allowed keys — do not copy `.env` directly over `.env.agent`), and re-run until both return `200`.

### Desktop infrastructure and services

4. **Step 4 — Start Docker Desktop, `force-mosquitto`, and `force-postgres`.**
   Ensure Docker Desktop is running, then start both containers and verify status:
   ```powershell
   docker start force-mosquitto
   docker compose --env-file .env.serving -f infra\serving\compose.yml up -d
   docker ps --filter "name=force-"
   ```
   Confirm `force-mosquitto` is `Up` and `force-postgres` is `Up (healthy)` on `127.0.0.1:5433`. Optional broker ACL checks: `edge\.venv\Scripts\python.exe edge\mqtt_check.py` and `edge\.venv\Scripts\python.exe intake\acl_check.py`.
   - **Corrective action if failed:** Inspect `docker logs force-mosquitto` and `docker logs force-postgres`. If Mosquitto reports password or ACL file permission errors, re-copy `/mosquitto/secrets` into `force-mosquitto-secrets` ([doc 05 — The broker on the desktop](05-platform-setup.md#the-broker-on-the-desktop)).

5. **Step 5 — Enable and start the three Windows scheduled tasks (`ForceBridge`, `ForceAgent`, `ForceServe`).**
   ```powershell
   Enable-ScheduledTask -TaskName ForceBridge, ForceAgent, ForceServe
   Start-ScheduledTask -TaskName ForceBridge
   Get-Content logs\bridge.log -Tail 20
   ```
   Confirm `logs\bridge.log` shows `connected` with no `AuthError`. `ForceAgent` (`:11` UTC) and `ForceServe` (`:12` UTC) run automatically on their hourly triggers (both skip `03:xx` UTC).
   - **Corrective action if failed:** Re-register any missing task with `infra\desktop\register-bridge-task.ps1`, `register-agent-task.ps1`, or `register-serve-task.ps1` ([doc 05 — Bridge auto-start](05-platform-setup.md#bridge-auto-start)). If `ForceBridge` exits with code `3`, check `Get-CimInstance Win32_Process` for an existing `bridge.py` process before restarting.

6. **Step 6 — Start the local dashboard backend (and optional web intake).**
   If `dashboard\dist` is missing or stale, build it first (`Push-Location dashboard; npm run build; Pop-Location`). Start the backend on `127.0.0.1:8081`:
   ```powershell
   serving\.venv\Scripts\python.exe -m serving.server
   ```
   Optionally, in a second terminal, start the web intake service on `127.0.0.1:8080`:
   ```powershell
   edge\.venv\Scripts\python.exe intake\intake_server.py
   ```
   - **Corrective action if failed:** Confirm `force-postgres` is healthy on `127.0.0.1:5433`, `.env.serving` exists, and port `8081` (or `8080`) is not already bound by another process.

### Cloud schedules and Raspberry Pi probe

7. **Step 7 — Log in to Databricks and unpause Jobs 1 and 2.**
   Sign in to the Databricks Free Edition workspace in a browser first (logging in restores scheduled execution after inactivity). Then unpause both jobs at their committed cadences:
   - Job 1 (`force_pipeline`): `"0 3 0/2 * * ?"` UTC (every 2 hours at `:03`).
   - Job 2 (`rebuild_baseline`): `"0 40 3 * * ?"` UTC (daily at `03:40`).

   Unpause them in the Databricks Workflows UI (**Schedules > Resume**), or via CLI after reading `<JOB1_ID>` and `<JOB2_ID>` from `databricks jobs list --output json`:
   ```powershell
   databricks jobs update --job-id <JOB1_ID> --json '{"new_settings":{"schedule":{"quartz_cron_expression":"0 3 0/2 * * ?","timezone_id":"UTC","pause_status":"UNPAUSED"}}}'
   databricks jobs update --job-id <JOB2_ID> --json '{"new_settings":{"schedule":{"quartz_cron_expression":"0 40 3 * * ?","timezone_id":"UTC","pause_status":"UNPAUSED"}}}'
   ```
   Because `resources/*.job.yml` commits `pause_status: PAUSED` (`R-079`), running `databricks bundle deploy` reconciles that field and will re-pause both jobs.
   - **Corrective action if failed:** Check `databricks auth describe` and verify job IDs with `databricks jobs list --output json`. If either job is missing, deploy the bundle first ([doc 05 — Deploying Job 1 and Job 2](05-platform-setup.md#deploying-job-1-and-job-2)), then unpause both jobs.

8. **Step 8 — Enable and start the Raspberry Pi probe (`force-probe`) (Pi, SSH).**
   SSH to `<PI_USER>@<PI_HOST>` and verify NTP clock sync before starting:
   ```bash
   timedatectl status
   sudo systemctl enable --now force-probe
   sudo systemctl status force-probe --no-pager
   journalctl -u force-probe -n 20 --no-pager
   ```
   Confirm `System clock synchronized: yes` and `force-probe` is `active (running)` with no broker auth or connection errors.
   - **Corrective action if failed:** If the clock is not yet synchronized, wait for NTP before expecting scans. If the broker connection fails, verify `force-mosquitto` is running on `<DESKTOP_IP>:1883`, Windows Firewall allows the Pi on port `1883`, and `/etc/force-probe/probe.env` matches the `probe-01` password ([doc 05 — The Pi](05-platform-setup.md#the-pi)).

### End-to-end verification

9. **Step 9 — Confirm a new probe scan is visible on the dashboard.**
   Wait for the next 15-minute UTC scan boundary (`:00`, `:15`, `:30`, or `:45`) and verify `logs\bridge.log` shows a new `bridge: landed ... (60 lines, ...)` entry. Then wait for the next even-hour `:03` UTC Job 1 run and `:12` `ForceServe` pull — or trigger one manual catch-up right after landing:
   ```powershell
   databricks jobs run-now <JOB1_ID>
   serving\.venv\Scripts\python.exe -m serving.publish
   ```
   Open `http://127.0.0.1:8081/` (or query `http://127.0.0.1:8081/api/source-health` and `http://127.0.0.1:8081/api/meta`) and confirm `probe-01` displays the new `last_seen_at`, `current_mode: CONNECTED`, `last_scan_complete: true` (60/60), `publish.status: ok`, and `deploy_enabled: true`.
   - **Corrective action if failed:** Trace the chain in order — Pi `journalctl -u force-probe` → desktop `logs\bridge.log` → Databricks Job 1 run output → desktop `logs\serve.log` — fix the first stalled stage, and re-verify the new scan on `http://127.0.0.1:8081/`.

## Stopping the live system

Follow Steps 1–6 in order so buffered events drain cleanly and no component restarts on its own.

1. **Step 1 — Drain and disable the Raspberry Pi probe (`force-probe`) (Pi, SSH).**
   Check `journalctl -u force-probe -n 20 --no-pager`. If the probe is in `BURST`, wait until it logs `drain_complete` (`backlog=0`) so queued scans publish and receive PUBACK (any unacked rows remaining in `/var/lib/force-probe/buffer.db` stay durably on disk via SQLite WAL). Then disable and stop the unit so `Restart=always` and Pi reboots cannot restart it:
   ```bash
   sudo systemctl disable --now force-probe
   systemctl is-active force-probe
   systemctl is-enabled force-probe
   ```
   Confirm `inactive` and `disabled`.

2. **Step 2 — Drain the bridge buffer, then disable and stop `ForceBridge`.**
   Wait until `logs\bridge.log` shows the final probe scan landed and `buffer_depth=0`. Disable the task first (blocks the 5-minute repetition and logon triggers), stop it, and wait up to 60 seconds for its shutdown drain and exit:
   ```powershell
   Disable-ScheduledTask -TaskName ForceBridge
   Stop-ScheduledTask -TaskName ForceBridge
   $deadline = (Get-Date).AddSeconds(60)
   while ((Get-CimInstance Win32_Process -Filter "Name='python.exe' OR Name='pythonw.exe'" |
           Where-Object CommandLine -like '*bridge.py*') -and (Get-Date) -lt $deadline) { Start-Sleep -Seconds 1 }
   Get-CimInstance Win32_Process -Filter "Name='python.exe' OR Name='pythonw.exe'" | Where-Object CommandLine -like '*bridge.py*'
   ```
   Confirm the final process check prints nothing.

3. **Step 3 — Disable and stop `ForceAgent` and `ForceServe`.**
   ```powershell
   Disable-ScheduledTask -TaskName ForceAgent, ForceServe
   Stop-ScheduledTask -TaskName ForceAgent, ForceServe
   Get-ScheduledTask -TaskName ForceBridge, ForceAgent, ForceServe | Select-Object TaskName, State
   Get-CimInstance Win32_Process -Filter "Name='python.exe' OR Name='pythonw.exe'" |
       Where-Object { $_.CommandLine -match 'bridge\.py|agent\.run|serving\.publish' }
   ```
   Confirm all three tasks show `Disabled` and zero `bridge.py`, `agent.run`, or `serving.publish` processes remain.

4. **Step 4 — Pause Databricks Jobs 1 and 2.**
   Wait for any already-running `force_pipeline` execution to finish so final landed files are ingested. Then pause both jobs in the Databricks UI (**Schedules > Pause**), via CLI:
   ```powershell
   databricks jobs update --job-id <JOB1_ID> --json '{"new_settings":{"schedule":{"quartz_cron_expression":"0 3 0/2 * * ?","timezone_id":"UTC","pause_status":"PAUSED"}}}'
   databricks jobs update --job-id <JOB2_ID> --json '{"new_settings":{"schedule":{"quartz_cron_expression":"0 40 3 * * ?","timezone_id":"UTC","pause_status":"PAUSED"}}}'
   ```
   or by running `databricks bundle deploy` (which reconciles `pause_status: PAUSED` from committed YAML). Confirm both schedules show `PAUSED`.

5. **Step 5 — Stop local HTTP servers and Docker containers gracefully.**
   Stop `serving.server` (port `8081`) and `intake_server.py` (port `8080`) with `Ctrl+C`. Then stop the broker gracefully (SIGTERM flushes `mosquitto.db` to `force-mosquitto-data`) and stop Postgres:
   ```powershell
   docker stop force-mosquitto
   docker compose --env-file .env.serving -f infra\serving\compose.yml stop
   docker ps --filter "name=force-"
   ```
   Explicitly stopped containers do not auto-restart under `--restart unless-stopped`. Confirm `docker ps` lists no running `force-` containers.

6. **Step 6 — Final stopped-state verification.**
   Confirm:
   - Pi: `force-probe` is `inactive` and `disabled`.
   - Desktop: `ForceBridge`, `ForceAgent`, and `ForceServe` are `Disabled` with no running processes; ports `8081` and `8080` are stopped.
   - Docker: `force-mosquitto` and `force-postgres` are stopped (`mosquitto.db` and `force-postgres-data` volumes preserved).
   - Databricks: `force_pipeline` and `rebuild_baseline` both show `pause_status: PAUSED`.
