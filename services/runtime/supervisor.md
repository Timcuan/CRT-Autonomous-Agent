# Runtime Supervisor Guide

1. Copy systemd units from `deploy/systemd/` to `/etc/systemd/system/`.
2. Run `sudo systemctl daemon-reload`.
3. Enable services:
   - `sudo systemctl enable --now crt-api`
   - `sudo systemctl enable --now crt-worker`
   - `sudo systemctl enable --now crt-telegram`
4. Verify:
   - `systemctl status crt-api`
   - `systemctl status crt-worker`
   - `systemctl status crt-telegram`
