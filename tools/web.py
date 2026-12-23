"""Read one page of the family or of the API of GitHub: HTTPS, three hosts, no redirect, bounded in size and time."""
import re
import socket
import ssl
import threading
from http.client import HTTPConnection, HTTPException, HTTPSConnection  # noqa: F401
from urllib.error import HTTPError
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
        connection.owner = request
        return connection
    return make


class PlainHandler(HTTPHandler):
    def http_open(self, request):
        return self.do_open(made(Plain, request), request)


class SecureHandler(HTTPSHandler):
    def https_open(self, request):
        return self.do_open(made(Secure, request), request, context=ssl.create_default_context())


opener = build_opener(NoRedirect(), PlainHandler(), SecureHandler()).open


def read(url, limit, seconds, accept="*/*", token=None):
    """The bytes of a page that answers 200. A token goes to the API of GitHub alone, and no redirect is followed.

    When the time is over, the connection is cut, so nothing goes on reading behind the caller."""
    if not ALLOWED.fullmatch(url):
        raise ValueError(f"address not allowed: {url}")
    request = Request(url, headers={"Accept": accept, "User-Agent": "ImpossibleFonts", "Cache-Control": "no-cache"})
    if token and url.startswith(API):
        request.add_header("Authorization", f"Bearer {token}")
    request.line, found, over = None, [], threading.Event()

    def work():
        try:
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
                found.append((data, None))
        except BaseException as error:
            found.append((None, error))

    reader = threading.Thread(target=work, name="web.read", daemon=True)
    reader.start()
    reader.join(seconds)
    if reader.is_alive():
        over.set()
        if request.line is not None:
            try:
                socket.socket.shutdown(request.line, socket.SHUT_RDWR)
            except OSError:
                pass  # It has ended by itself.
        reader.join(STEP)
        raise TimeoutError(f"no complete answer in {seconds:.0f} seconds")
    data, error = found[0]
    if error:
        raise error
    return data
