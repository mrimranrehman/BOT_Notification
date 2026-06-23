from . import __version__ as app_version

app_name = "bot_marketing_notification"
app_title = "BOT Marketing Notification App"
app_publisher = "Your Company"
app_description = "Central admin panel to manage multiple ERPNext sites and broadcast marketing notifications to them"
app_email = "admin@example.com"
app_license = "MIT"

# Includes in <head>
# ------------------
app_include_js = "/assets/bot_marketing_notification/js/bot_marketing_notification.js"

# Scheduled Tasks
# ---------------
scheduler_events = {
	"cron": {
		# every 15 minutes: ping all active sites and update status/last_ping
		"*/15 * * * *": [
			"bot_marketing_notification.bot_marketing_notification.tasks.ping_all_sites"
		]
	},
	"hourly": [
		"bot_marketing_notification.bot_marketing_notification.tasks.retry_failed_broadcasts"
	],
}

# Fixtures (optional - export custom roles etc if needed later)
# fixtures = []
