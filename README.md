# LundProxy Python SDK

<a href="#get-started"><img src="https://raw.githubusercontent.com/lundproxy/python-sdk/main/assets/python-sdk.svg" width="100%" alt="LundProxy Python SDK — Proxies in Python. Get started."></a>

<a href="#get-started"><img src="https://raw.githubusercontent.com/lundproxy/python-sdk/main/assets/get-started.png" width="131" alt="Get started"></a>
<a href="https://www.lundproxy.com/developers/?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=python_sdk&amp;utm_content=documentation"><img src="https://raw.githubusercontent.com/lundproxy/python-sdk/main/assets/documentation.png" width="160" alt="Documentation"></a>
<a href="https://www.lundproxy.com/app/?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=python_sdk&amp;utm_content=dashboard"><img src="https://raw.githubusercontent.com/lundproxy/python-sdk/main/assets/dashboard.png" width="128" alt="Dashboard"></a>
<a href="https://lundproxy.github.io/unlimited-residential-proxies/"><img src="https://raw.githubusercontent.com/lundproxy/python-sdk/main/assets/cost-calculator.svg" width="160" alt="Cost calculator"></a>
<a href="https://t.me/lundproxy?text=I%27d%20like%20help%20getting%20started%20with%20the%20LundProxy%20Python%20SDK."><img src="https://raw.githubusercontent.com/lundproxy/python-sdk/main/assets/telegram.png" width="117" alt="Telegram"></a>

Configure a [LundProxy](https://www.lundproxy.com/) proxy once and use it with **Requests, HTTPX or Playwright**. The SDK selects the right regional hostname, escapes credentials for HTTP clients and keeps the original values for Playwright. It runs locally with **Python 3.10+** and has no runtime dependencies.

[Get started](#get-started) · [Choose a gateway](#choose-a-gateway) · [Client examples](#client-examples) · [Troubleshooting](#troubleshooting) · [Tests](#tests)

## Get started

Install the [v0.1.0 release](https://github.com/lundproxy/python-sdk/releases/tag/v0.1.0) directly from GitHub:

```sh
python -m pip install https://github.com/lundproxy/python-sdk/releases/download/v0.1.0/lundproxy-0.1.0-py3-none-any.whl
```

Once the release appears on [PyPI](https://pypi.org/project/lundproxy/), you can also install by package name:

```sh
pip install lundproxy
```

Try this offline. You don't need an account or a proxy connection to check the configuration:

```python
from lundproxy import Proxy, gateway

proxy = Proxy(gateway("rotating", "us"), 12345)
print(proxy.server)  # http://us.proxy.lundproxy.com:12345
```

### First request

In the [dashboard](https://www.lundproxy.com/app/), generate credentials for your plan. Replace the example port and both placeholders below. Use the **full proxy username** including any country and session settings, not your website login.

```sh
pip install requests
```

```python
import requests
from lundproxy import Proxy, gateway

proxy = Proxy(
    host=gateway("premium", "eu"),
    port=12345,  # replace with your assigned port
    username="your-proxy-username",
    password="your-proxy-password",
)

response = requests.get(
    "https://api64.ipify.org?format=json", proxies=proxy.requests(), timeout=20
)
response.raise_for_status()
print(response.json()["ip"])
```

This optional request uses your plan and shows the exit IP seen by ipify. The SDK itself never sends a request. Don't commit real credentials. Only `proxy.server` is a credential-free URL; treat `proxy.url`, `proxy.requests()` and `proxy.playwright()` as secrets.

## Choose a gateway

| Product | Host to pass to `Proxy` | How to choose |
| --- | --- | --- |
| Rotating Proxies | `gateway("rotating", "us")` | Regional entry for per-GB or thread plans |
| Premium Residential | `gateway("premium", "eu")` | Regional entry with your generated targeting settings |
| Unmetered Residential Ports | Assigned hostname or IP | Use the specific port allocated to your worker |
| Unlimited Residential | Assigned hostname | Use the dedicated port on your speed plan |
| High-Bandwidth | `gateway("bandwidth-threads", "as")` | For thread plans only; use the assigned host for custom pools |

The region selects the **entry gateway**, not the exit country. Use `us`, `eu` or `as` (also `asia`). For example, a worker in Europe can use `eu.residential.lundproxy.com` and target a different country with the username generated in the console.

For an assigned host, pass the bare hostname or IP and the port separately. Omit **both** credentials only if your source IP is allowlisted:

```python
from lundproxy import Proxy

proxy = Proxy("assigned-host.example", 12345)  # replace both values
```

[Compare products](https://www.lundproxy.com/developers/guides/proxy-product-selection/) · [Sessions and exit countries](https://www.lundproxy.com/developers/guides/session-geo-rotation/) · [Plans and pricing](https://www.lundproxy.com/pricing.html)

## Client examples

Reuse the `proxy` object from the first request. Install only the client you need. The SDK doesn't import any of these libraries.

### HTTPX

Install `httpx` (0.27 or newer). Pass the URL directly; the username and password have already been escaped.

```python
import httpx

with httpx.Client(proxy=proxy.url, timeout=20) as client:
    response = client.get("https://api64.ipify.org?format=json")
    response.raise_for_status()
    print(response.json()["ip"])
```

### Playwright

Run `pip install playwright` and `python -m playwright install chromium` first. Playwright takes a server URL and separate username and password fields.

```python
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch(proxy=proxy.playwright())
    try:
        page = browser.new_page()
        page.goto("https://example.com/", timeout=20_000)
        print(page.title())
    finally:
        browser.close()
```

## Troubleshooting

**Why did I get a 407?** Check the assigned port, complete proxy username, password and IP allowlist. Pass raw credentials to `Proxy`; don't percent-encode them first.

**Do I need `scheme="https"` to visit an HTTPS page?** No. The scheme describes the client-to-gateway connection. The default `http` gateway can tunnel HTTPS destinations. Use `https` only when both the gateway and client support TLS to the proxy.

**How do I keep the same session?** Generate a sticky session for a compatible plan, then reuse the complete generated username. The SDK preserves your session settings; it doesn't create session IDs or allocate IPs.

[Connection diagnostics](https://github.com/lundproxy/cli) · [Proxy error guide](https://www.lundproxy.com/developers/guides/proxy-errors-retries/) · [Report an SDK issue](https://github.com/lundproxy/python-sdk/issues)

## Tests

From a checkout of this repository, in a fresh virtual environment:

```sh
python -m pip install .
python -I -m unittest discover -s tests -v
```

Tests run against the installed package without using a live proxy. When reporting an issue, include your Python and client versions and a minimal example with placeholder credentials.
