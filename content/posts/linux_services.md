+++
date = '2025-11-18'
draft = false
title = 'Linux Services with systemd'
+++

systemd starts, stops and supervises processes on most modern Linux distributions. A unit file describes what should run and how. Once you know the shape of that file, managing a background job is the same on almost every distribution.

### A simple service unit

Create `/etc/systemd/system/my-backup.service`:

```ini
[Unit]
Description=My backup job
Wants=network-online.target
After=network-online.target

[Service]
Type=oneshot
User=shivam
ExecStart=/usr/local/bin/my-backup.sh

[Install]
WantedBy=multi-user.target
```

`[Unit]` holds the description and the ordering. `After=network-online.target` starts this unit after the network is online, but by itself it does not pull that target in. `Wants=` does that, so the two lines belong together.

`[Service]` describes the process. `Type=oneshot` is for a command that finishes and exits, such as a backup script. A long-running program normally uses the default `Type=simple`.

`[Install]` tells systemd when the unit should start during boot. `WantedBy=multi-user.target` means normal multi-user startup.

Use absolute paths in `ExecStart`. systemd does not run a shell, so pipes and redirects need to be wrapped, for example `ExecStart=/bin/sh -c '...'`.

### Starting and checking the service

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now my-backup.service
systemctl status my-backup.service
systemctl cat my-backup.service
systemctl is-active my-backup.service
systemctl is-enabled my-backup.service
sudo systemctl restart my-backup.service
sudo systemctl disable --now my-backup.service
```

Run `daemon-reload` after you edit a unit file, otherwise systemd still uses the old version. `enable --now` enables the unit at boot and starts it immediately. `cat` shows the unit file as systemd reads it, including any drop-in overrides.

### Restarting a long-running process

For a daemon that should stay up, a restart policy belongs in the `[Service]` section:

```ini
[Service]
Type=simple
ExecStart=/usr/bin/my-daemon
Restart=on-failure
RestartSec=5s
```

`Restart=on-failure` restarts after a non-zero exit. `Restart=always` also restarts after a clean exit, which is useful for a service that is meant to run forever. systemd does not restart a unit you deliberately stopped with `systemctl stop`.

### Timers instead of cron

A timer is a unit with a `.timer` name that triggers the service with the same base name. Create `/etc/systemd/system/my-backup.timer`:

```ini
[Unit]
Description=Run the backup every day

[Timer]
OnCalendar=*-*-* 05:00:00
Persistent=true

[Install]
WantedBy=timers.target
```

```bash
sudo systemctl enable --now my-backup.timer
systemctl list-timers
```

`OnCalendar` uses the form `weekday year-month-day hour:minute:second`, and `*` means any value. `Persistent=true` runs the job once at boot if the machine was off when it was due. Use `systemctl list-timers` to see the next run and the last result.

For a scheduled job, enable the timer and not the service. The timer starts the service when it is due.

`OnCalendar` follows the clock. For an interval relative to an event, use `OnBootSec=20min` for twenty minutes after boot or `OnUnitActiveSec=10min` for ten minutes after the last run. `AccuracySec` controls how loosely systemd may treat the time; a wider value lets the system group wakeups.

### A small amount of sandboxing

A service does not need access to the whole machine. A few directives cover the common cases:

```ini
[Service]
ExecStart=/usr/local/bin/my-backup.sh
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ReadWritePaths=/var/lib/myapp
```

`NoNewPrivileges=true` stops the process from gaining privileges through setuid binaries. `PrivateTmp=true` gives it a private `/tmp`. `ProtectSystem=strict` mounts most of the filesystem read-only, and `ReadWritePaths` opens the specific directories the job needs to write. Add only what the service actually needs; start small and check the logs.

### Reading logs

```bash
journalctl -u my-backup.service -f
journalctl -u my-backup.service --since today
journalctl -u my-backup.service -n 50 --no-pager
```

`-u` filters by unit and `-f` follows new lines. Logs are collected by journald, so the script does not need to write its own log file unless you want one.

### Configuration and environment

Do not export variables in the shell that starts the service. Put them in a file and point the unit at it:

```ini
[Service]
EnvironmentFile=/etc/my-backup.env
ExecStart=/usr/local/bin/my-backup.sh
```

Keep that file readable only by the user who runs the service. Reload and restart after changing it.

### User services

Units placed in `~/.config/systemd/user` are managed with `systemctl --user` and do not need root. They are useful for tools that only matter to one login. If the job should keep running while the user is not logged in, enable lingering with `loginctl enable-linger <user>`.

### Common mistakes

- Forgetting `daemon-reload` after an edit.
- Using a relative path in `ExecStart`.
- Expecting shell syntax to work without `/bin/sh -c`.
- Enabling both the timer and the service for a scheduled job.
- Leaving `Wants=network-online.target` out when the job needs the network.
- Using `Restart=always` for a job that should run exactly once.

## References

[1] . systemd : <a href='https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html'>systemd.service manual</a>

[2] . systemd : <a href='https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html'>systemd.timer manual</a>

[3] . Arch Linux : <a href='https://wiki.archlinux.org/title/Systemd/Timers'>systemd timers guide</a>
