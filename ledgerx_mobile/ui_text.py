"""Every sentence the module shows that comes from the engine or the API, in English.
The call sites translate them with frappe._(); tools/ar.py holds the Arabic."""

MESSAGES = {
	"bad_url": "The download folder is not a valid web address. It must start with http:// or https://.",
	"bad_file": "A file name may only have letters, digits, dots, dashes and underscores, and must end with .apk.",
	"bad_server": "The server address is not valid. It must start with http:// or https://.",
	"bad_qr_text": "This text cannot be turned into a QR code.",
	"not_permitted": "Only desk users can open the Mobile Apps page.",
}

NOTICES = {
	"missing": "The server address is not known yet. Write it in Mobile Apps Settings.",
	"local": "This address only works on this computer or the same Wi-Fi. A phone elsewhere cannot reach it. Open this page through your public link, or write the public address in Mobile Apps Settings.",
	"temporary": "This is a temporary tunnel link. It changes every time the tunnel restarts, so the apps will need the new address each time. A domain fixes this.",
	"plain_http": "This address is not secure (http). Use https when you can.",
}

# shown on every card, in order
INSTALL_STEPS = [
	"Open the link or scan the code with the phone camera, and download the file.",
	"Open the downloaded file. If Android refuses, allow the browser to install unknown apps when it asks.",
	"If Play Protect warns about the app, choose Install anyway: the app is not published on a store.",
	"Open the app, type the server address from the first card, and press Connect.",
]
