"""Read one page of the family or of the API of GitHub: HTTPS, two hosts, no redirect, bounded in size and time."""
import queue
import re
import threading
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener

ALLOWED = re.compile(r"https://(?:(?:[a-z0-9]+\.)?impossibleos\.co|api\.github\.com)/[ -~]*")


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


opener = build_opener(NoRedirect()).open


def within(seconds, work):
    """The result of work, or TimeoutError once the time is over, whatever it still waits for."""
    done = queue.SimpleQueue()

    def go():
        try:
            done.put((work(), None))
        except BaseException as error:
            done.put((None, error))

    threading.Thread(target=go, daemon=True).start()
    try:
        value, error = done.get(timeout=seconds)
    except queue.Empty:
        raise TimeoutError(f"no complete answer in {seconds} seconds") from None
    if error:
        raise error
    return value


def read(url, limit, seconds, accept="*/*"):
    """The bytes of a page that answers 200. No token is sent and no redirect followed."""
    if not ALLOWED.fullmatch(url):
        raise ValueError(f"address not allowed: {url}")
    request = Request(url, headers={"Accept": accept, "User-Agent": "ImpossibleFonts", "Cache-Control": "no-cache"})

    def work():
        try:
            answer = opener(request, timeout=30)
        except HTTPError as error:
            error.close()
            raise
        with answer as reply:
            if reply.status != 200:
                raise ValueError(f"{url}: status {reply.status}")
            data = reply.read(limit + 1)
            if len(data) > limit:
                raise ValueError(f"{url}: too large")
            if int(reply.headers.get("Content-Length") or len(data)) != len(data):
                raise ValueError(f"{url}: incomplete answer")
            return data

    return within(seconds, work)
