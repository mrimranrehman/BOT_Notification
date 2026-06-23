from frappe import _


def get_data():
	return [
		{
			"label": _("Fleet Management"),
			"items": [
				{
					"type": "doctype",
					"name": "ERPNext Site",
					"label": _("ERPNext Site"),
					"description": _("Inventory of managed ERPNext sites/servers"),
				},
				{
					"type": "doctype",
					"name": "Broadcast Message",
					"label": _("Broadcast Message"),
					"description": _("Send notifications to all or selected sites"),
				},
			],
		}
	]
