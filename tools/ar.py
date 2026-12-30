"""Arabic for every string the Mobile Apps module shows. gen.py writes translations/ar.csv from it."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ledgerx_mobile import ui_text  # noqa: E402
from ledgerx_mobile.engine import apps  # noqa: E402

AR = {
	# module, roles, doctypes, fields
	"Mobile Apps": "تطبيقات الموبايل", "Mobile Apps Manager": "مدير تطبيقات الموبايل",
	"Mobile App Item": "تطبيق موبايل", "Mobile Apps Settings": "إعدادات تطبيقات الموبايل",
	"Show": "إظهار", "App": "التطبيق", "File Name": "اسم الملف", "Who Needs It": "لمن", "Opens Page": "يفتح صفحة",
	"Key": "المفتاح", "What It Is For": "الغرض منه", "Download Folder": "مجلد التنزيل", "Server Address": "عنوان الخادم",
	"Apps": "التطبيقات", "Table Was Filled": "تمت تعبئة الجدول",
	"The name of the .apk file in the download folder.": "اسم ملف الـ apk الموجود في مجلد التنزيل.",
	"The address the .apk files are published at. Leave empty for the LedgerX GitHub releases. Change it when you host the files yourself.":
		"العنوان اللي ملفات الـ apk منشورة عليه. اتركه فاضي لاستخدام إصدارات LedgerX على GitHub. غيّره لما تستضيف الملفات بنفسك.",
	"The address the apps connect to, for example https://erp.example.com. Write it once you have a domain. Leave empty to use the address you opened the Mobile Apps page with.":
		"العنوان اللي التطبيقات بتتصل بيه، مثلاً https://erp.example.com. اكتبه لما يبقى عندك دومين. اتركه فاضي لاستخدام العنوان اللي فتحت بيه صفحة تطبيقات الموبايل.",
	# page
	"Download": "تنزيل", "Copy": "نسخ", "Refresh": "تحديث", "Open Settings": "فتح الإعدادات",
	"Scan with the phone camera": "امسح الكود بكاميرا الموبايل",
	"Install steps": "خطوات التثبيت", "Needs": "يحتاج", "Server": "الخادم",
	"Type this address in each app the first time you open it, or scan the code.": "اكتب العنوان ده في كل تطبيق أول مرة تفتحه، أو امسح الكود.",
	"Android phones only": "للموبايلات الأندرويد فقط",
	"iPhones cannot install these files. On an iPhone, open the site in Safari and choose Add to Home Screen.":
		"الآيفون مش بيثبّت الملفات دي. على الآيفون افتح الموقع من سفاري واختار إضافة إلى الشاشة الرئيسية.",
	"If the download says Not Found, no build has been published yet. Run Build Android apps in the Actions tab of the ledgerx_mobile repository on GitHub.":
		"لو التنزيل قال Not Found يبقى لسه ما اتنشرش أي بناء. شغّل Build Android apps من تبويب Actions في مستودع ledgerx_mobile على GitHub.",
	"No apps are switched on. Open Mobile Apps Settings and tick Show on the apps you want.": "مفيش تطبيقات مفعّلة. افتح إعدادات تطبيقات الموبايل وفعّل إظهار التطبيقات اللي عايزها.",
	"The page could not be loaded.": "تعذّر تحميل الصفحة.",
}
for _code, _text in ui_text.MESSAGES.items():
	AR.setdefault(_text, "")
for _code, _text in ui_text.NOTICES.items():
	AR.setdefault(_text, "")
for _text in ui_text.INSTALL_STEPS:
	AR.setdefault(_text, "")
for _app in apps.DEFAULT_APPS:
	for _key in ("title", "audience", "role_hint"):
		AR.setdefault(_app[_key], "")

AR.update({
	ui_text.MESSAGES["bad_url"]: "مجلد التنزيل مش عنوان ويب صحيح. لازم يبدأ بـ http:// أو https://.",
	ui_text.MESSAGES["bad_file"]: "اسم الملف يقبل حروفاً إنجليزية وأرقاماً ونقاطاً وشرطات فقط، ولازم ينتهي بـ .apk.",
	ui_text.MESSAGES["bad_server"]: "عنوان الخادم مش صحيح. لازم يبدأ بـ http:// أو https://.",
	ui_text.MESSAGES["bad_qr_text"]: "مش ممكن تحويل النص ده لكود QR.",
	ui_text.MESSAGES["not_permitted"]: "صفحة تطبيقات الموبايل لمستخدمي النظام فقط.",
	ui_text.NOTICES["missing"]: "عنوان الخادم لسه مش معروف. اكتبه في إعدادات تطبيقات الموبايل.",
	ui_text.NOTICES["local"]: "العنوان ده بيشتغل بس على الكمبيوتر ده أو نفس الواي فاي. موبايل في مكان تاني مش هيوصله. افتح الصفحة من رابطك العام، أو اكتب العنوان العام في إعدادات تطبيقات الموبايل.",
	ui_text.NOTICES["temporary"]: "ده رابط نفق مؤقت. بيتغيّر كل ما النفق يتعمله إعادة تشغيل، فالتطبيقات هتحتاج العنوان الجديد كل مرة. الدومين بيحل ده.",
	ui_text.NOTICES["plain_http"]: "العنوان ده مش آمن (http). استخدم https لو تقدر.",
	ui_text.INSTALL_STEPS[0]: "افتح الرابط أو امسح الكود بكاميرا الموبايل، ونزّل الملف.",
	ui_text.INSTALL_STEPS[1]: "افتح الملف اللي نزل. لو أندرويد رفض، اسمح للمتصفح بتثبيت التطبيقات غير المعروفة لما يسألك.",
	ui_text.INSTALL_STEPS[2]: "لو Play Protect حذّرك، اختار تثبيت على أي حال: التطبيق مش منشور على متجر.",
	ui_text.INSTALL_STEPS[3]: "افتح التطبيق، واكتب عنوان الخادم من الكارت الأول، واضغط اتصال.",
	"Laundry Customer": "عميل المغسلة", "Laundry Driver": "مندوب المغسلة", "Employee Portal": "بوابة الموظف",
	"Salesman": "مندوب المبيعات", "Fleet Driver": "سائق النقل", "Barcode Scanner": "ماسح الباركود", "Scanner User": "مستخدم الماسح",
	"Restaurant Cashier": "كاشير المطعم", "Kitchen Screen": "شاشة المطبخ", "Restaurant Kitchen": "مطبخ المطعم",
	"Cashiers and waiters: open tables, take orders, send them to the kitchen and take payment.": "الكاشير والجرسونات: فتح الطاولات وتسجيل الطلبات وإرسالها للمطبخ وتحصيل الدفع.",
	"The kitchen: the dishes waiting at each station, from new to served.": "المطبخ: الأطباق المنتظرة عند كل محطة، من الجديد حتى التقديم.",
	"Anyone who counts, receives or looks up stock: scan with the camera, works without internet.": "كل من يجرد أو يستلم أو يبحث عن المخزون: يمسح بالكاميرا ويعمل بدون إنترنت.",
	"Customers who send their clothes and carpets to the laundry: they place and follow orders.": "العملاء اللي بيبعتوا هدومهم وسجادهم للمغسلة: بيطلبوا وبيتابعوا طلباتهم.",
	"Drivers who collect and deliver laundry orders and confirm each handover with its code.": "المندوبين اللي بيستلموا ويسلّموا طلبات المغسلة ويأكدوا كل تسليم بالكود.",
	"Employees: leave balance, requests, advances, attendance and penalties.": "الموظفين: رصيد الإجازات والطلبات والسلف والحضور والجزاءات.",
	"Sales representatives in the field: customers, orders and collections.": "مندوبو المبيعات في الميدان: العملاء والطلبات والتحصيل.",
	"Fleet drivers: trips, fuel and vehicle follow-up.": "سائقو النقل: الرحلات والوقود ومتابعة المركبات.",
	"Any customer account": "أي حساب عميل", "Employee": "موظف", "Sales User": "مستخدم مبيعات", "Fleet Driver ": "",
})
AR.pop("Fleet Driver ", None)
