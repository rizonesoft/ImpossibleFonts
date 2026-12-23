"""The net, bounded in time and size. `read` takes a page of the family or an answer of GitHub: HTTPS, three hosts, no redirect.
`visit` asks whether a page anywhere is there, and reads nothing of it."""
import ipaddress
import re
import socket
import ssl
import threading
from http.client import HTTPConnection, HTTPException, HTTPSConnection  # noqa: F401
from urllib.error import HTTPError
from urllib.parse import quote, urljoin, urlsplit
from urllib.request import HTTPHandler, HTTPRedirectHandler, HTTPSHandler, Request, build_opener

ALLOWED = re.compile(r"https://(?:(?:[a-z0-9]+\.)?impossibleos\.co|api\.github\.com|raw\.githubusercontent\.com)/[ -~]*")
API = "https://api.github.com/"
STEP = 30  # Seconds in which the next byte must come.


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


class Plain(HTTPConnection):
    """A connection whose socket the request knows from the start, so that it can be cut at any time."""
    def connect(self):
        super().connect()
        self.owner.line = self.sock


class Secure(HTTPSConnection):
    def connect(self):
        HTTPConnection.connect(self)
        self.sock = self._context.wrap_socket(self.sock, server_hostname=self.host, do_handshake_on_connect=False)
        self.owner.line = self.sock
        self.sock.do_handshake()


def made(kind, request):
    def make(*args, **more):
        connection = kind(*args, **more)
        connection.owner = request.line
        return connection
    return make


class PlainHandler(HTTPHandler):
    def http_open(self, request):
        return self.do_open(made(Plain, request), request)


class SecureHandler(HTTPSHandler):
    def https_open(self, request):
        return self.do_open(made(Secure, request), request, context=ssl.create_default_context())


opener = build_opener(NoRedirect(), PlainHandler(), SecureHandler()).open


def within(seconds, work):
    """What `work(line, over)` returns. When the time is over its connection is cut, so nothing goes on reading behind the caller."""
    line, found, over = Line(), [], threading.Event()

    def run():
        try:
            found.append((work(line, over), None))
        except BaseException as error:
            found.append((None, error))

    reader = threading.Thread(target=run, name="web.read", daemon=True)
    reader.start()
    reader.join(seconds)
    if reader.is_alive():
        over.set()
        if line.line is not None:
            try:
                socket.socket.shutdown(line.line, socket.SHUT_RDWR)
            except OSError:
                pass  # It has ended by itself.
        reader.join(1)  # Only a name that nobody resolves takes longer, and then no byte is read any more.
        raise TimeoutError(f"no complete answer in {seconds:.0f} seconds")
    data, error = found[0]
    if error:
        raise error
    return data


class Line:
    line = None  # The socket of the connection that is open now.


def read(url, limit, seconds, accept="*/*", token=None):
    """The bytes of a page that answers 200. A token goes to the API of GitHub alone, and no redirect is followed."""
    if not ALLOWED.fullmatch(url):
        raise ValueError(f"address not allowed: {url}")
    request = Request(url, headers={"Accept": accept, "User-Agent": "ImpossibleFonts", "Cache-Control": "no-cache"})
    if token and url.startswith(API):
        request.add_header("Authorization", f"Bearer {token}")

    def work(line, over):
        request.line = line
        try:
            answer = opener(request, timeout=min(STEP, seconds))
        except HTTPError as error:
            error.close()
            raise
        with answer as reply:
            if reply.status != 200:
                raise ValueError(f"{url}: status {reply.status}")
            data = b""
            while not over.is_set() and len(data) <= limit and (part := reply.read1(min(65536, limit + 1 - len(data)))):
                data += part
            if len(data) > limit:
                raise ValueError(f"{url}: too large")
            if int(reply.headers.get("Content-Length") or len(data)) != len(data):
                raise ValueError(f"{url}: incomplete answer")
            return data

    return within(seconds, work)


class Known(HTTPSConnection):
    """A connection to the numbers that were checked. The name is resolved once and serves for the certificate alone."""
    def __init__(self, host, numbers, line, timeout):
        super().__init__(host, timeout=timeout, context=ssl.create_default_context())
        self.numbers, self.owner = numbers, line

    def connect(self):
        for more, number in zip(reversed(range(len(self.numbers))), self.numbers):
            try:
                self.sock = socket.create_connection((number, 443), self.timeout)
                break
            except OSError:
                if not more:
                    raise
        self.owner.line = self.sock
        self.sock = self._context.wrap_socket(self.sock, server_hostname=self.host, do_handshake_on_connect=False)
        self.owner.line = self.sock
        self.sock.do_handshake()


def public(address):
    """(name, its numbers, what to ask for) of a plain HTTPS address, when each number is a public one."""
    parts = urlsplit(address)
    if parts.scheme != "https" or not parts.hostname or parts.username or parts.port not in (None, 443):
        raise ValueError("not a plain HTTPS address")
    numbers = list(dict.fromkeys(where[0] for *_, where in socket.getaddrinfo(parts.hostname, 443, type=socket.SOCK_STREAM)))
    for number in map(ipaddress.ip_address, numbers):
        if not number.is_global or number.is_multicast:
            raise ValueError("a private address")
    target = quote(parts.path or "/", safe="/%:@!$&'()*+,;=~-._") + ("?" + quote(parts.query, safe="/%:@!$&'()*+,;=~-._?") if parts.query else "")
    return parts.hostname, numbers, target


def visit(address, seconds):
    """The status of a page anywhere, after at most five redirects. No body is read, and each address is checked by itself."""
    def work(line, over):
        where = address
        for _ in range(6):
            host, numbers, target = public(where)
            if over.is_set():
                break
            connection = Known(host, numbers, line, min(STEP, seconds))
            try:
                connection.request("GET", target, headers={"User-Agent": "ImpossibleFonts", "Accept": "text/html,*/*"})
                answer = connection.getresponse()
                onward = answer.headers.get("Location")
                if answer.status not in (301, 302, 303, 307, 308) or not onward:
                    return answer.status
                where = urljoin(where, onward)
            finally:
                connection.close()
        raise OSError("too many redirects")

    return within(seconds, work)
