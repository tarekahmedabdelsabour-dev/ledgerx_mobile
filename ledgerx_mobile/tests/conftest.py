"""A small stand-in for frappe (the sandbox has none), shared by the tests of the frappe-side code."""
import importlib
import sys
import types

import pytest


class Thrown(Exception):
	pass


def forget(*shorts):
	"""Drop our modules from sys.modules AND from the package, or `from ledgerx_mobile import x` returns a copy
	still bound to an earlier test's stand-in."""
	pkg = sys.modules.get("ledgerx_mobile")
	for short in shorts:
		sys.modules.pop("ledgerx_mobile." + short, None)
		if pkg is not None and hasattr(pkg, short):
			delattr(pkg, short)


class Row(dict):
	"""A child-table row: attribute access plus as_dict(), like a frappe row."""

	def __getattr__(self, key):
		return self.get(key)

	def as_dict(self):
		return dict(self)


@pytest.fixture
def stub():
	f = types.ModuleType("frappe")
	f.user_type = {"a@b.c": "System User", "web@b.c": "Website User", "Administrator": "System User"}
	f.session = types.SimpleNamespace(user="a@b.c")
	f.settings = types.SimpleNamespace(download_base="", server_address="", apps=[])
	f.can_write = True
	f._ = lambda s, *a: s
	f.whitelist = lambda **kw: (lambda fn: fn)
	f.PermissionError = PermissionError

	def throw(msg, exc=None, title=None):
		raise Thrown(msg)

	f.throw = throw
	f.has_permission = lambda doctype, ptype="read", **kw: f.can_write
	f.get_single = lambda dt: f.settings
	f.db = types.SimpleNamespace(get_value=lambda dt, name, field: f.user_type.get(name), exists=lambda *a, **k: True)
	sys.modules["frappe"] = f

	def load(name):
		forget("api", "install")
		return importlib.import_module("ledgerx_mobile." + name)

	f.load = load
	yield f
	forget("api", "install")
	sys.modules.pop("frappe", None)
