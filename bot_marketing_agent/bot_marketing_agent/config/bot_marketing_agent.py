from frappe import _


def get_data():
	return [
		{
			"label": _("BOT Marketing Agent"),
			"items": [
				{
					"type": "doctype",
					"name": "Fleet Message Log",
					"label": _("Fleet Message Log"),
					"description": _("Audit log of broadcasts received from the central BOT Marketing Notification App"),
				}
			],
		}
	]
