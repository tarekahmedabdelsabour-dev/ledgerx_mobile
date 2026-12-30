# تطبيقات ليدجر إكس للموبايل (أندرويد)

خمس تطبيقات من نفس الكود، كل واحد بيفتح بوابته من الخادم، وله أيقونة على شاشة الموبايل:

| التطبيق | يفتح | الملف |
|---|---|---|
| عميل المغسلة | `/laundry` | `LedgerX-Laundry-Customer.apk` |
| مندوب المغسلة | `/laundry-staff` | `LedgerX-Laundry-Driver.apk` |
| بوابة الموظف | `/my-hr` | `LedgerX-Employee.apk` |
| مندوب المبيعات | `/salesman` | `LedgerX-Salesman.apk` |
| سائق ليدجر إكس (النقل) | `/driver` | `LedgerX-Fleet-Driver.apk` |
| ماسح الباركود | `/scanner` | `LedgerX-Scanner.apk` |
| كاشير المطعم | `/restaurant-pos` | `LedgerX-Restaurant.apk` |
| مطبخ المطعم | `/kitchen-display` | `LedgerX-Kitchen.apk` |

التطبيق غلاف بسيط: شاشة بتسأل عن عنوان الخادم مرة واحدة وتفتكره، وبعدها بتفتح البوابة. كل البيانات والدخول بيتم على الخادم نفسه. الموظف والمبيعات والنقل بيطلبوا إذن الموقع (GPS) لما الصفحة تحتاجه، والماسح بيطلب إذن الكاميرا. الماسح بيفتح نفس صفحة `/scanner` اللي في مديول الماسح على النظام، فأي تعديل فيها بيظهر في الاتنين. والكاميرا في أي متصفح أو تطبيق محتاجة عنوان `https` (رابط النفق أو الدومين)، مش `http` على IP الشبكة.

## صفحة "تطبيقات الموبايل" في النظام

المستودع ده فيه كمان تطبيق Frappe (`ledgerx_mobile`) بيضيف أيقونة **تطبيقات الموبايل** على الشاشة الرئيسية. بتفتح صفحة فيها:
- **عنوان الخادم** (مع زرار نسخ وكود QR)، لأن كل تطبيق بيسأل عليه أول مرة. لو العنوان `localhost` أو رابط نفق مؤقت بيظهر تنبيه.
- **كارت لكل تطبيق** فيه زرار **تنزيل** وكود QR يتمسح من الموبايل، وخطوات التثبيت تحتهم.
- **إعدادات تطبيقات الموبايل**: مجلد التنزيل (الافتراضي إصدارات GitHub)، وعنوان الخادم لما يبقى عندك دومين، وإظهار أو إخفاء كل تطبيق.

التركيب (من فولدر الـ bench):

```
git clone https://github.com/tarekahmedabdelsabour-dev/ledgerx_mobile apps/ledgerx_mobile
uv pip install -e apps/ledgerx_mobile --python env/bin/python
sed -i -e '$a\' sites/apps.txt && (grep -qx ledgerx_mobile sites/apps.txt || echo ledgerx_mobile >> sites/apps.txt)
bench --site mysite.localhost install-app ledgerx_mobile
bench --site mysite.localhost migrate
bench build --app ledgerx_mobile
```

الصفحة مفتوحة لكل مستخدمي النظام (مش للعملاء)، وتعديل الإعدادات لدور **Mobile Apps Manager** أو مدير النظام. الصفحة بتدّيك الروابط والأكواد بس، لكن بناء التطبيقات نفسه من GitHub Actions.

## البناء (على GitHub، مفيش حاجة تتركّب على جهازك)
1. افتح المستودع على GitHub ← تبويب **Actions** ← **Build Android apps** ← **Run workflow**.
2. اتركه فاضي لحد ما يبقى عندك دومين. بعد الدومين اكتب `https://your-domain.com` وكده التطبيق بيتقفل عليه.
3. استنى حوالي 10 دقايق. هيظهر **Release** جديد فيه ملفات التطبيقات الستة.

## التثبيت من الرابط
- عميل المغسلة: `https://github.com/tarekahmedabdelsabour-dev/ledgerx_mobile/releases/latest/download/LedgerX-Laundry-Customer.apk`
- مندوب المغسلة: `https://github.com/tarekahmedabdelsabour-dev/ledgerx_mobile/releases/latest/download/LedgerX-Laundry-Driver.apk`
- الموظف: `https://github.com/tarekahmedabdelsabour-dev/ledgerx_mobile/releases/latest/download/LedgerX-Employee.apk`
- كاشير المطعم: `https://github.com/tarekahmedabdelsabour-dev/ledgerx_mobile/releases/latest/download/LedgerX-Restaurant.apk`
- مطبخ المطعم: `https://github.com/tarekahmedabdelsabour-dev/ledgerx_mobile/releases/latest/download/LedgerX-Kitchen.apk`
- مندوب المبيعات: `https://github.com/tarekahmedabdelsabour-dev/ledgerx_mobile/releases/latest/download/LedgerX-Salesman.apk`
- سائق النقل: `https://github.com/tarekahmedabdelsabour-dev/ledgerx_mobile/releases/latest/download/LedgerX-Fleet-Driver.apk`
- ماسح الباركود: `https://github.com/tarekahmedabdelsabour-dev/ledgerx_mobile/releases/latest/download/LedgerX-Scanner.apk`

على الموبايل: افتح الرابط، نزّل الملف، وافتحه. أول مرة أندرويد بيطلب تسمح للمتصفح بـ "تثبيت تطبيقات من مصادر غير معروفة".

## أول فتح
اكتب عنوان الخادم (مثلاً رابط النفق الحالي) واضغط اتصال. لتغيير الخادم بعدها اضغط **تغيير الخادم** في شاشة الاتصال.
رابط النفق المجاني بيتغيّر كل مرة، فلحد الدومين هتكتب الجديد كل مرة.

## التوقيع (مهم للتحديثات)
- من غير إعدادات، كل بناء بيتوقّع بمفتاح مؤقت، فتحديث التطبيق يحتاج حذف القديم الأول.
- لتحديث بدون حذف: في GitHub ← Settings ← Secrets ← Actions أضف بنفسك: `ANDROID_KEYSTORE_BASE64` و`KEYSTORE_PASSWORD` و`KEY_ALIAS` و`KEY_PASSWORD`. لا تبعتهم في أي محادثة.

## الحدود
- **iPhone:** مفيش APK لآيفون. الحل تثبيت الصفحة من سفاري (إضافة للشاشة الرئيسية) أو App Store بعد الدومين.
- جُرّب بناء تطبيق المغسلة وتثبيته وفتح شاشة الاتصال على موبايل فعلي. **لم يُجرَّب بعد:** تسجيل الدخول داخل التطبيق، والكاميرا ورفع الصور، وإذن الموقع (GPS) في التطبيقات التلاتة الجديدة، وبناؤها.
