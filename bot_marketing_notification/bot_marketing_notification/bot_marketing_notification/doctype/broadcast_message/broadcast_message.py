import frappe
from frappe.model.document import Document
from frappe.utils import now_datetime
import requests


class BroadcastMessage(Document):
	def get_target_sites(self):
		if self.target_type == "All Sites":
			return frappe.get_all(
				"ERPNext Site",
				filters={"disabled": 0},
				fields=["name", "site_url", "api_key"],
			)
		else:
			site_names = [row.site for row in self.target_sites]
			if not site_names:
				frappe.throw("Please select at least one site, or choose 'All Sites'.")
			return frappe.get_all(
				"ERPNext Site",
				filters={"name": ["in", site_names], "disabled": 0},
				fields=["name", "site_url", "api_key"],
			)


def _send_to_site(site_row, title, message, notification_type):
	"""site_row: dict with name, site_url, api_key. Returns (status, response_text)."""
	site_doc = frappe.get_doc("ERPNext Site", site_row["name"])
	secret = site_doc.get_password("api_secret", raise_exception=False)
	headers = {}
	if site_doc.api_key and secret:
		headers["Authorization"] = f"token {site_doc.api_key}:{secret}"

	url = site_doc.site_url.rstrip("/") + "/api/method/bot_marketing_agent.api.receive_notification"
	try:
		resp = requests.post(
			url,
			headers=headers,
			json={"title": title, "message": message, "notification_type": notification_type},
			timeout=15,
		)
		if resp.status_code == 200:
			return "Success", resp.text[:140]
		return "Failed", f"HTTP {resp.status_code}: {resp.text[:120]}"
	except Exception as e:
		return "Failed", str(e)[:140]


def _record_log(broadcast_name, site_name, status, response_text):
	doc = frappe.get_doc("Broadcast Message", broadcast_name)
	doc.append(
		"logs",
		{
			"site": site_name,
			"status": status,
			"response": response_text,
			"timestamp": now_datetime(),
		},
	)
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	return doc


def _finalize_status(broadcast_name):
	doc = frappe.get_doc("Broadcast Message", broadcast_name)
	statuses = [row.status for row in doc.logs]
	if not statuses:
		final = "Failed"
	elif all(s == "Success" for s in statuses):
		final = "Sent"
	elif all(s == "Failed" for s in statuses):
		final = "Failed"
	else:
		final = "Partially Failed"
	doc.db_set("status", final, update_modified=False)
	doc.db_set("sent_on", now_datetime(), update_modified=False)
	frappe.db.commit()


def run_broadcast(broadcast_name, site_names=None):
	"""Background job: send to all (or given) target sites and log results."""
	doc = frappe.get_doc("Broadcast Message", broadcast_name)
	doc.db_set("status", "Sending", update_modified=False)
	frappe.db.commit()

	if site_names:
		sites = frappe.get_all(
			"ERPNext Site",
			filters={"name": ["in", site_names], "disabled": 0},
			fields=["name", "site_url", "api_key"],
		)
	else:
		sites = doc.get_target_sites()

	for site_row in sites:
		status, response_text = _send_to_site(
			site_row, doc.title, doc.message, doc.notification_type
		)
		_record_log(broadcast_name, site_row["name"], status, response_text)

	_finalize_status(broadcast_name)


@frappe.whitelist()
def send_broadcast(broadcast_name):
	"""Called from the form's 'Send' button. Enqueues a background job."""
	doc = frappe.get_doc("Broadcast Message", broadcast_name)
	if doc.status not in ("Draft", "Failed", "Partially Failed"):
		frappe.throw("This broadcast has already been sent or is in progress.")

	# clear old logs on a fresh send
	doc.logs = []
	doc.save(ignore_permissions=True)

	frappe.enqueue(
		"bot_marketing_notification.bot_marketing_notification.doctype.broadcast_message.broadcast_message.run_broadcast",
		queue="short",
		broadcast_name=broadcast_name,
	)
	return {"status": "queued"}


@frappe.whitelist()
def resend_failed(broadcast_name):
	"""Resend only to sites that failed last time."""
	doc = frappe.get_doc("Broadcast Message", broadcast_name)
	failed_sites = list({row.site for row in doc.logs if row.status == "Failed"})
	if not failed_sites:
		frappe.throw("No failed deliveries to resend.")

	# remove old failed log rows for these sites; keep successes
	doc.logs = [row for row in doc.logs if row.status != "Failed"]
	doc.save(ignore_permissions=True)

	frappe.enqueue(
		"bot_marketing_notification.bot_marketing_notification.doctype.broadcast_message.broadcast_message.run_broadcast",
		queue="short",
		broadcast_name=broadcast_name,
		site_names=failed_sites,
	)
	return {"status": "queued", "sites": failed_sites}
