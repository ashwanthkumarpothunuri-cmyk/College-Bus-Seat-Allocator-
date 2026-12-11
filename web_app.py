"""College Bus Seat Allocator - web interface with NO installs needed.

Uses only Python's standard library. Run:  python web_app.py
Then open http://localhost:8000 in your browser (it opens by itself).
Needs allocator.py in the same folder.
"""
import html
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, quote, urlparse

import allocator as al

PORT = 8000
ROUTE_NAMES = list(al.ROUTES)

CSS = """
body{font-family:Calibri,Arial,sans-serif;background:#F3F4F6;color:#1F2937;margin:0}
.wrap{max-width:720px;margin:0 auto;padding:24px}
h1{margin:0 0 4px} .sub{color:#6B7280;margin-bottom:20px}
.tabs a{display:inline-block;padding:8px 14px;margin:0 6px 8px 0;border-radius:20px;background:#fff;
 color:#1F2937;text-decoration:none;border:1px solid #D1D5DB}
.tabs a.on{background:#F5B301;border-color:#F5B301;font-weight:bold}
.stats{display:flex;gap:12px;margin:12px 0}
.stat{flex:1;background:#fff;border-radius:10px;padding:12px;text-align:center}
.stat b{display:block;font-size:26px}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:12px 0}
.seat{border-radius:8px;padding:10px 4px;text-align:center;background:#E5E7EB;color:#6B7280}
.seat.taken{background:#F5B301;color:#1F2937}
.card{background:#fff;border-radius:10px;padding:16px;margin:16px 0}
input,select,button{font-size:16px;padding:8px;margin:4px 6px 4px 0}
button{background:#1F2937;color:#fff;border:0;border-radius:6px;cursor:pointer}
.msg{padding:10px 14px;border-radius:8px;margin:12px 0}
.success{background:#D1FAE5}.warning{background:#FEF3C7}.error{background:#FEE2E2}
"""


def page(route, kind="", msg=""):
    data = al.load()
    info, total = data[route], al.ROUTES[route]
    q = quote(route)
    tabs = "".join(
        f'<a class="{"on" if r == route else ""}" href="/?route={quote(r)}">{html.escape(r)}</a>'
        for r in ROUTE_NAMES
    )
    seats = ""
    for n in range(1, total + 1):
        who = info["seats"].get(str(n))
        seats += f'<div class="seat {"taken" if who else ""}"><b>{n}</b><br>{html.escape(who) if who else "free"}</div>'
    wl = ", ".join(f"{i}. {html.escape(s)}" for i, s in enumerate(info["waitlist"], 1)) or "empty"
    opts = '<option value="">Any free seat</option>' + "".join(
        f'<option value="{s}">{s}</option>' for s in al.free_seats(data, route))
    flash = f'<div class="msg {html.escape(kind)}">{html.escape(msg)}</div>' if msg else ""
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>College Bus Seat Allocator</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><style>{CSS}</style></head><body><div class="wrap">
<h1>🚌 College Bus Seat Allocator</h1><div class="sub">Book a seat on your route. Full bus? You join the waitlist.</div>
<div class="tabs">{tabs}</div>{flash}
<div class="stats"><div class="stat"><b>{len(info['seats'])}/{total}</b>Filled</div>
<div class="stat"><b>{total - len(info['seats'])}</b>Free</div><div class="stat"><b>{len(info['waitlist'])}</b>Waitlist</div></div>
<div class="grid">{seats}</div><p><b>Waitlist:</b> {wl}</p>
<div class="card"><h3>Book a seat</h3><form method="post" action="/book">
<input type="hidden" name="route" value="{html.escape(route)}">
<input name="student" placeholder="Student name / ID" required><select name="seat">{opts}</select>
<button>Book seat</button></form></div>
<div class="card"><h3>Cancel booking</h3><form method="post" action="/cancel">
<input type="hidden" name="route" value="{html.escape(route)}">
<input name="student" placeholder="Student name / ID" required><button>Cancel booking</button></form></div>
</div></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def _route(self, value):
        return value if value in al.ROUTES else ROUTE_NAMES[0]

    def do_GET(self):
        u = urlparse(self.path)
        if u.path != "/":
            self.send_error(404)
            return
        qs = parse_qs(u.query)
        body = page(self._route(qs.get("route", [""])[0]),
                    qs.get("kind", [""])[0], qs.get("msg", [""])[0]).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        form = parse_qs(self.rfile.read(length).decode("utf-8"))
        route = self._route(form.get("route", [""])[0])
        student = form.get("student", [""])[0]
        data = al.load()
        if self.path == "/book":
            kind, msg = al.book(data, route, student, form.get("seat", [""])[0] or None)
        elif self.path == "/cancel":
            kind, msg = al.cancel(data, route, student)
        else:
            self.send_error(404)
            return
        self.send_response(303)
        self.send_header("Location", f"/?route={quote(route)}&kind={kind}&msg={quote(msg)}")
        self.end_headers()

    def log_message(self, *args):
        pass  # keep the terminal quiet


if __name__ == "__main__":
    print(f"Open http://localhost:{PORT}  (press Ctrl+C to stop)")
    webbrowser.open(f"http://localhost:{PORT}")
    HTTPServer(("", PORT), Handler).serve_forever()
