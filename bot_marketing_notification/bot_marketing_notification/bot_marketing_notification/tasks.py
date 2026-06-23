import frappe


def ping_all_sites():
	"""Runs every 15 minutes via cron. Health-checks every non-disabled site."""
	sites = frappe.get_all("ERPNext Site", filters={"disabled": 0}, pluck="name")
	for site_name in sites:
		try:
			doc = frappe.get_doc("ERPNext Site", site_name)
			doc.ping()
		except Exception:
			frappe.log_error(
				title=f"BOT Marketing Notification: ping failed for {site_name}",
				message=frappe.get_traceback(),
			)


def retry_failed_broadcasts():
	"""Runs hourly. Auto-retries broadcasts that are Partially Failed or Failed,
	but only once per hour, and only for messages created in the last 24 hours
	(to avoid endlessly retrying very old messages)."""
	from frappe.utils import add_to_date, now_datetime

	cutoff = add_to_date(now_datetime(), hours=-24)
	names = frappe.get_all(
		"Broadcast Message",
		filters={
			"status": ["in", ["Failed", "Partially Failed"]],
			"creation": [">=", cutoff],
		},
		pluck="name",
	)
	for name in names:
		try:
			from bot_marketing_notification.bot_marketing_notification.doctype.broadcast_message.broadcast_message import (
				resend_failed,
			)

			resend_failed(name)
		except Exception:
			frappe.log_error(
				title=f"BOT Marketing Notification: auto-retry failed for {name}",
				message=frappe.get_traceback(),
			)
