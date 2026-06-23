# BOT Marketing Notification App

A central admin panel (Frappe app) to:
- Keep an inventory of ERPNext sites/servers you manage, with credentials and tags.
- Health-check each site periodically.
- Send broadcast messages (shown as Notifications) to all sites or a selected subset.

This app must be installed on your **control/admin** site.
Each **managed** ERPNext site must have the companion `bot_marketing_agent` app installed
(it exposes the API endpoint that receives messages and creates Notification Logs).

## Install

    bench get-app bot_marketing_notification /path/to/bot_marketing_notification
    bench --site yoursite.local install-app bot_marketing_notification

## Setup

1. Go to **ERPNext Site** list, add each managed site:
   - URL (e.g. https://client1.example.com)
   - API Key / API Secret (generate these on the managed site, under the
     Administrator's User > API Access > Generate Keys, OR create a dedicated
     "Fleet Agent" user with just the rights needed)
2. Click **Check Connection** on a site to verify it's reachable (requires
   bot_marketing_agent app installed there).
3. Go to **Broadcast Message**, write your message, choose target (All Sites /
   Selected Sites), and click **Send**.
4. Check the **Broadcast Log** child table on the message for per-site delivery
   status, and use **Resend Failed** to retry only the failures.

A scheduled job pings every active site every 15 minutes and updates its
status/last_ping.
