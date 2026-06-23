frappe.ui.form.on("ERPNext Site", {
	refresh(frm) {
		if (!frm.is_new()) {
			frm.add_custom_button(__("Check Connection"), function () {
				frappe.call({
					method: "bot_marketing_notification.bot_marketing_notification.doctype.erpnext_site.erpnext_site.check_connection",
					args: { site_name: frm.doc.name },
					freeze: true,
					freeze_message: __("Pinging site..."),
					callback: function (r) {
						if (r.message) {
							frappe.show_alert({
								message: __("Status: {0}", [r.message.status]),
								indicator: r.message.status === "Active" ? "green" : "red",
							});
							frm.reload_doc();
						}
					},
				});
			});
		}
	},
});
