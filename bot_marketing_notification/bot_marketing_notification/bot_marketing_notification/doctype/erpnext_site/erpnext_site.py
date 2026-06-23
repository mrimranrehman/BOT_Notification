import frappe
from frappe.model.document import Document
from frappe.utils import now_datetime
import requests


class ERPNextSite(Document):
	def get_auth_header(self):
		secret = self.get_password("api_secret", raise_exception=False)
		if not self.api_key or not secret:
			return None
		return {"Authorization": f"token {self.api_key}:{secret}"}

	def ping(self, timeout=10):
		"""Hit the bot_marketing_agent ping endpoint on the remote site and update status."""
		url = self.site_url.rstrip("/") + "/api/method/bot_marketing_agent.api.ping"
		headers = self.get_auth_header()
		try:
			resp = requests.get(url, headers=headers, timeout=timeout)
			if resp.status_code == 200:
				self.db_set("status", "Active", update_modified=False)
				self.db_set("last_response", resp.text[:140], update_modified=False)
			else:
				self.db_set("status", "Unreachable", update_modified=False)
				self.db_set(
					"last_response",
					f"HTTP {resp.status_code}: {resp.text[:120]}",
					update_modified=False,
				)
		except Exception as e:
			self.db_set("status", "Unreachable", update_modified=False)
			self.db_set("last_response", str(e)[:140], update_modified=False)
		finally:
			self.db_set("last_ping", now_datetime(), update_modified=False)
		frappe.db.commit()


@frappe.whitelist()
def check_connection(site_name):
	"""Called from the form's 'Check Connection' button."""
	doc = frappe.get_doc("ERPNext Site", site_name)
	doc.ping()
	doc.reload()
	return {"status": doc.status, "last_response": doc.last_response, "last_ping": doc.last_ping}
