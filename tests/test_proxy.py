import unittest
from urllib.parse import unquote, urlsplit

from lundproxy import Proxy, gateway


class ProxyTests(unittest.TestCase):
    def test_regions(self):
        for product, label in (("rotating", "proxy"), ("premium", "residential"),
                               ("bandwidth-threads", "proxy")):
            for region in ("us", "as", "eu"):
                self.assertEqual(gateway(product, region.upper()), f"{region}.{label}.lundproxy.com")
        self.assertEqual(gateway("premium", "Asia"), gateway("premium", "as"))
        for product, region in [("unlimited", "eu"), ("unmetered", "as"), ("rotating", "uk")]:
            with self.assertRaises(ValueError):
                gateway(product, region)

    def test_credentials(self):
        user, password = "user-session-XY@123", "pass:%/@?# +"
        proxy = Proxy("eu.proxy.lundproxy.com", 12345, user, password)
        self.assertNotIn("user-session", repr(proxy))
        self.assertNotIn("pass:", repr(proxy))
        self.assertEqual(proxy.requests(), dict(http=proxy.url, https=proxy.url))
        self.assertEqual(unquote(urlsplit(proxy.url).password), password)
        self.assertEqual(unquote(urlsplit(proxy.url).username), user)
        self.assertEqual(proxy.playwright(), dict(server=proxy.server, username=user, password=password))

    def test_allowlist(self):
        p = Proxy("192.0.2.1", 443, scheme="https")
        self.assertEqual(p.playwright(), {"server": "https://192.0.2.1:443"})
        self.assertEqual(p.url, p.server)
        self.assertEqual(Proxy("2001:db8::1", 9000).url, "http://[2001:db8::1]:9000")

    def test_invalid(self):
        for args in [("secret@host", 443), ("https://host", 443), ("host/path", 443),
                     ("host", 0), ("host", True), ("host", 65536), ("host", 80, "secret"),
                     ("host", 80, "user", ""), ("host", 80, "user:secret", "pass"),
                     ("host", 80, "name", "secret\n"), ("host", 80, None, None, "ftp")]:
            with self.assertRaises(ValueError) as err:
                Proxy(*args)
            self.assertNotIn("secret", str(err.exception))
