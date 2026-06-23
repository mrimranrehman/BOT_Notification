# BOT Marketing Agent

Install this tiny app on every ERPNext site you want to manage centrally via
`erpnext_fleet_manager`. It exposes two whitelisted API endpoints:

- `bot_marketing_agent.api.ping` — health check, used by the admin app to verify
  connectivity and update site status.
- `bot_marketing_agent.api.receive_notification` — receives a broadcast message and
  creates a Notification Log entry (visible in the bell icon) for users on
  this site. Also stores a copy in the **Fleet Message Log** doctype so you
  can audit what was received locally.

## Install

    bench get-app bot_marketing_agent /path/to/bot_marketing_agent
    bench --site clientsite.local install-app bot_marketing_agent

## Authentication

Generate an API Key/Secret for a user on this site (User > API Access >
Generate Keys) and enter those same values against this site's entry in the
central BOT Marketing Notification App's "ERPNext Site" doctype. The user should have at least
enough permission to create Notification Log / Fleet Message Log records —
a dedicated "BOT Marketing Agent" user with minimal rights is recommended rather than
using Administrator's keys.

## Who gets notified

By default `receive_notification` creates a Notification Log for every
**enabled System User** on the site, so it shows up in everyone's bell icon.
Adjust `get_recipients()` in `bot_marketing_agent/api.py` if you want to target a
specific role instead (e.g. only System Managers).
