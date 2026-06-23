from setuptools import setup, find_packages

with open("requirements.txt") as f:
	install_requires = f.read().strip().split("\n")

setup(
	name="bot_marketing_notification",
	version="0.0.1",
	description="Central admin panel to manage multiple ERPNext sites and broadcast marketing notifications to them",
	author="Your Company",
	author_email="admin@example.com",
	packages=find_packages(),
	zip_safe=False,
	include_package_data=True,
	install_requires=install_requires,
)
