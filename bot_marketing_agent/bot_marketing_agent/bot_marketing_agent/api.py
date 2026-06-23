import frappe
from frappe.utils import now_datetime


@frappe.whitelist()
def ping():
	"""Simple health-check endpoint used by the central BOT Marketing Notification App."""
	return {
		"status": "ok",
		"site": frappe.local.site,
		"time": str(now_datetime()),
	}


def get_recipients():
	"""Returns the list of user emails who should receive the notification.
	Default: every enabled, non-system user excluded -- i.e. all enabled users.
	Adjust this if you only want System Managers or a specific role notified.
	"""
	return frappe.get_all(
		"User",
		filters={"enabled": 1, "user_type": "System User"},
		pluck="name",
	)


@frappe.whitelist(methods=["POST"])
def receive_notification(title, message, notification_type="Information"):
	"""Endpoint called by the central BOT Marketing Notification App to push a broadcast message.
	Creates a Notification Log for every enabled user (so it shows in the bell
	icon) and stores an audit copy in Fleet Message Log.
	"""
	if not title or not message:
		frappe.throw("title and message are required")

	# audit copy
	log = frappe.get_doc(
		{
			"doctype": "Fleet Message Log",
			"title": title,
			"message": message,
			"notification_type": notification_type,
			"received_on": now_datetime(),
		}
	)
	log.insert(ignore_permissions=True)

	# push to every enabled user's notification bell
	for user in get_recipients():
		try:
			frappe.get_doc(
				{
					"doctype": "Notification Log",
					"subject": title,
					"email_content": message,
					"for_user": user,
					"type": "Alert",
				}
			).insert(ignore_permissions=True)
		except Exception:
			frappe.log_error(
				title=f"BOT Marketing Agent: failed to notify {user}",
				message=frappe.get_traceback(),
			)

	frappe.db.commit()
	return {"status": "received", "recipients": len(get_recipients()), "log": log.name}
