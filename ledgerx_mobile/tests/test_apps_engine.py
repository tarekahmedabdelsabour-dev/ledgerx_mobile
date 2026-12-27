"""Pure rules for the Mobile Apps page: addresses, download links, warnings and QR images. No frappe needed."""
import pytest

from ledgerx_mobile.engine import apps
from ledgerx_mobile.engine.apps import AppsError


# --- the folder the APKs are published in --------------------------------------------------------------

def test_the_default_base_is_this_repos_latest_release():
	assert apps.DEFAULT_BASE == "https://github.com/tarekahmedabdelsabour-dev/ledgerx_mobile/releases/latest/download/"


@pytest.mark.parametrize("raw", ["https://example.com/dl", "https://example.com/dl/", "  https://example.com/dl/  "])
def test_a_base_always_ends_with_one_slash(raw):
	assert apps.normalize_base(raw) == "https://example.com/dl/"


def test_an_empty_base_falls_back_to_the_default():
	assert apps.normalize_base("") == apps.DEFAULT_BASE
	assert apps.normalize_base(None) == apps.DEFAULT_BASE


@pytest.mark.parametrize("raw", ["ftp://example.com/dl", "javascript:alert(1)", "https://user:pw@example.com/", "example.com/dl", "https://", "//example.com"])
def test_a_base_must_be_a_plain_http_or_https_address(raw):
	with pytest.raises(AppsError) as err:
		apps.normalize_base(raw)
	assert err.value.code == "bad_url"


@pytest.mark.parametrize("raw", ["https://example.com/dl?x=1", "https://example.com/dl#top", "https://@evil.com/", "https://example.com:99999/"])
def test_a_base_with_a_query_fragment_empty_credentials_or_bad_port_is_refused(raw):
	with pytest.raises(AppsError) as err:
		apps.normalize_base(raw)
	assert err.value.code == "bad_url"


def test_a_download_link_is_base_plus_file_name():
	assert apps.download_url("https://example.com/dl/", "LedgerX-Employee.apk") == "https://example.com/dl/LedgerX-Employee.apk"


@pytest.mark.parametrize("name", ["", "x.zip", "../x.apk", "a/b.apk", "a b.apk", "x.apk?y=1", "x.apk#z", ".apk", "é.apk"])
def test_a_file_name_is_a_plain_apk_name(name):
	with pytest.raises(AppsError) as err:
		apps.download_url("https://example.com/dl/", name)
	assert err.value.code == "bad_file"


# --- the address the phone apps must be given -------------------------------------------------------------

@pytest.mark.parametrize("raw,expected", [
	("https://erp.example.com", "https://erp.example.com"),
	("https://erp.example.com/desk/mobile-apps?x=1#y", "https://erp.example.com"),
	("http://192.168.1.5:8000/", "http://192.168.1.5:8000"),
	("  https://ERP.Example.com  ", "https://erp.example.com"),
])
def test_a_server_address_is_cut_down_to_its_origin(raw, expected):
	assert apps.server_origin(raw) == expected


@pytest.mark.parametrize("raw", ["", "erp.example.com", "ftp://erp.example.com", "https://user:pw@erp.example.com", "javascript:alert(1)"])
def test_a_bad_server_address_is_refused(raw):
	with pytest.raises(AppsError) as err:
		apps.server_origin(raw)
	assert err.value.code == "bad_server"


def test_an_overlong_server_address_is_refused():
	with pytest.raises(AppsError) as err:
		apps.server_origin("https://" + "a" * 300 + ".example.com")
	assert err.value.code == "bad_server"


def test_the_owners_address_wins_over_the_one_the_browser_used():
	assert apps.pick_server("https://erp.example.com", "https://abc.trycloudflare.com") == "https://erp.example.com"
	assert apps.pick_server("", "https://abc.trycloudflare.com/desk") == "https://abc.trycloudflare.com"
	assert apps.pick_server(None, None) == ""


@pytest.mark.parametrize("url,notice", [
	("http://localhost:8000", "local"),
	("http://mysite.localhost:8000", "local"),
	("http://127.0.0.1:8000", "local"),
	("http://192.168.1.20:8000", "local"),
	("http://10.0.0.4", "local"),
	("http://172.16.5.5", "local"),
	("http://laptop.local:8000", "local"),
	("https://strong-fox-quiz.trycloudflare.com", "temporary"),
	("http://erp.example.com", "plain_http"),
	("https://erp.example.com", None),
	("http://172.32.0.1", "plain_http"),  # 172.32 is a public range, not private
	("", "missing"),
])
def test_an_address_gets_the_right_warning(url, notice):
	assert apps.server_notice(url) == notice


# --- the QR image -------------------------------------------------------------------------------------------

def test_a_qr_is_an_inline_svg_that_a_reader_decodes_to_the_same_text():
	zxingcpp = pytest.importorskip("zxingcpp")
	cairosvg = pytest.importorskip("cairosvg")
	PIL = pytest.importorskip("PIL.Image")
	import io

	text = "https://github.com/tarekahmedabdelsabour-dev/ledgerx_mobile/releases/latest/download/LedgerX-Employee.apk"
	svg = apps.qr_svg(text)
	assert svg.startswith("<svg") and "</svg>" in svg and "<?xml" not in svg
	png = cairosvg.svg2png(bytestring=svg.encode(), output_width=600, output_height=600, background_color="white")
	result = zxingcpp.read_barcodes(PIL.open(io.BytesIO(png)).convert("L"))
	assert [r.text for r in result] == [text]


def test_a_qr_has_no_script_and_scales_with_its_box():
	svg = apps.qr_svg("https://example.com")
	assert "<script" not in svg.lower() and "onload" not in svg.lower()
	assert "viewBox" in svg


def test_a_qr_refuses_empty_or_huge_text():
	for bad in ("", "x" * 600):
		with pytest.raises(AppsError) as err:
			apps.qr_svg(bad)
		assert err.value.code == "bad_qr_text"


# --- the cards -----------------------------------------------------------------------------------------------------

ROWS = [
	{"app_key": "employee", "title": "Employee Portal", "audience": "Staff", "apk_file": "LedgerX-Employee.apk", "role_hint": "", "enabled": 1},
	{"app_key": "salesman", "title": "Salesman", "audience": "Reps", "apk_file": "LedgerX-Salesman.apk", "role_hint": "Sales User", "enabled": 0},
	{"app_key": "x", "title": "Broken", "audience": "", "apk_file": "../evil.apk", "role_hint": "", "enabled": 1},
]


def test_cards_skip_hidden_apps_and_bad_rows_and_carry_links():
	cards = apps.build_cards(ROWS, "https://example.com/dl/")
	assert [c["key"] for c in cards] == ["employee"]
	card = cards[0]
	assert card["download_url"] == "https://example.com/dl/LedgerX-Employee.apk"
	assert card["qr"].startswith("<svg")
	assert card["title"] == "Employee Portal" and card["audience"] == "Staff"


def test_the_default_apps_match_the_five_apps_this_repo_builds():
	import json
	import os

	flavors = json.load(open(os.path.join(os.path.dirname(__file__), "..", "..", "flavors.json"), encoding="utf-8"))
	assert {a["apk_file"] for a in apps.DEFAULT_APPS} == {f["apkName"] for f in flavors.values()}
	assert {a["app_key"] for a in apps.DEFAULT_APPS} == set(flavors)
	assert len({a["title"] for a in apps.DEFAULT_APPS}) == len(apps.DEFAULT_APPS)
