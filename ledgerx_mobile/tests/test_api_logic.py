"""get_apps against a stand-in for frappe: who may call it, which address wins, what a bad setting does."""
import pytest

from ledgerx_mobile.engine.apps import DEFAULT_APPS
from ledgerx_mobile.tests.conftest import Row, Thrown


def _rows(**override):
	return [Row(dict(a, enabled=1, **override)) for a in DEFAULT_APPS]


def test_a_desk_user_gets_the_server_and_one_card_per_enabled_app(stub):
	stub.settings.apps = _rows()
	r = stub.load("api").get_apps("https://erp.example.com/desk/mobile-apps")
	assert r["server"]["url"] == "https://erp.example.com" and r["server"]["qr"].startswith("<svg") and r["server"]["notice"] == ""
	assert [c["key"] for c in r["apps"]] == ["customer", "driver", "employee", "salesman", "fleet", "scanner", "restaurant", "kitchen"]
	assert len(r["steps"]) == 4 and r["can_edit"] is True


@pytest.mark.parametrize("user", ["Guest", "web@b.c", "nobody@b.c"])
def test_only_system_users_may_ask(stub, user):
	stub.session.user = user
	with pytest.raises(Thrown):
		stub.load("api").get_apps("https://erp.example.com")


def test_the_owners_address_beats_the_browsers(stub):
	stub.settings.server_address = "https://erp.example.com/anything"
	stub.settings.apps = _rows()
	r = stub.load("api").get_apps("https://abc.trycloudflare.com")
	assert r["server"]["url"] == "https://erp.example.com"


def test_a_temporary_or_local_address_comes_with_a_warning(stub):
	api = stub.load("api")
	assert api.get_apps("https://abc.trycloudflare.com")["server"]["notice_kind"] == "temporary"
	assert api.get_apps("http://mysite.localhost:8000")["server"]["notice_kind"] == "local"
	assert api.get_apps(None)["server"] == {"url": "", "qr": "", "notice": "The server address is not known yet. Write it in Mobile Apps Settings.", "notice_kind": "missing"}


def test_a_garbage_address_from_the_browser_is_ignored_but_the_owners_is_reported(stub):
	api = stub.load("api")
	assert api.get_apps("javascript:alert(1)")["server"]["url"] == ""
	stub.settings.server_address = "not an address"
	with pytest.raises(Thrown, match="server address"):
		api.get_apps("https://erp.example.com")


def test_a_bad_download_folder_is_reported_not_swallowed(stub):
	stub.settings.download_base = "ftp://files.example.com/"
	with pytest.raises(Thrown, match="download folder"):
		stub.load("api").get_apps("https://erp.example.com")


def test_the_download_folder_setting_is_used_and_hidden_or_broken_rows_are_skipped(stub):
	stub.settings.download_base = "https://files.example.com/apks"
	rows = _rows()
	rows[0]["enabled"] = 0
	rows[1]["apk_file"] = "../evil.apk"
	stub.settings.apps = rows
	r = stub.load("api").get_apps("https://erp.example.com")
	assert [c["key"] for c in r["apps"]] == ["employee", "salesman", "fleet", "scanner", "restaurant", "kitchen"]
	assert r["apps"][0]["download_url"] == "https://files.example.com/apks/LedgerX-Employee.apk"


def test_a_viewer_without_write_permission_gets_no_settings_button(stub):
	stub.can_write = False
	assert stub.load("api").get_apps("https://erp.example.com")["can_edit"] is False


def test_a_huge_address_from_the_browser_is_ignored_not_fatal(stub):
	stub.settings.apps = _rows()
	r = stub.load("api").get_apps("https://" + "a" * 600 + ".example.com")
	assert r["server"]["url"] == "" and len(r["apps"]) == len(DEFAULT_APPS)


def test_the_settings_button_asks_about_the_settings_doctype(stub):
	calls = []
	stub.has_permission = lambda doctype, ptype="read", **kw: calls.append((doctype, ptype)) or True
	stub.load("api").get_apps("https://erp.example.com")
	assert ("Mobile Apps Settings", "write") in calls
