frappe.ui.form.on("Broadcast Message", {
	refresh(frm) {
		if (!frm.is_new() && ["Draft", "Failed", "Partially Failed"].includes(frm.doc.status)) {
			frm.add_custom_button(__("Send"), function () {
				frappe.confirm(
					__("Send this message to {0}?", [
						frm.doc.target_type === "All Sites"
							? "ALL active sites"
							: (frm.doc.target_sites || []).length + " selected site(s)",
					]),
					function () {
						frappe.call({
							method:
								"bot_marketing_notification.bot_marketing_notification.doctype.broadcast_message.broadcast_message.send_broadcast",
							args: { broadcast_name: frm.doc.name },
							freeze: true,
							freeze_message: __("Queuing broadcast..."),
							callback: function () {
								frappe.show_alert({
									message: __("Broadcast queued. Refresh to see delivery status."),
									indicator: "blue",
								});
								frm.reload_doc();
							},
						});
					}
				);
			}).addClass("btn-primary");
		}

		if (!frm.is_new() && (frm.doc.logs || []).some((r) => r.status === "Failed")) {
			frm.add_custom_button(__("Resend Failed"), function () {
				frappe.call({
					method:
						"bot_marketing_notification.bot_marketing_notification.doctype.broadcast_message.broadcast_message.resend_failed",
					args: { broadcast_name: frm.doc.name },
					freeze: true,
					freeze_message: __("Resending to failed sites..."),
					callback: function () {
						frappe.show_alert({ message: __("Resend queued."), indicator: "blue" });
						frm.reload_doc();
					},
				});
			});
		}
	},
});
