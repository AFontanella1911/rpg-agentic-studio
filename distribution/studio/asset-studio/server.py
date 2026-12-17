"""Loopback-only UI for the local library."""
import io
import json
from http.server import BaseHTTPRequestHandler
from socketserver import TCPServer
from urllib.parse import unquote
from studio import HOME, CATEGORIES, LIMIT, read, process


def serve(lib, port):
    mz = (lib.root.parent / "game.rmmzproject").is_file() and (HOME / "modular.py").is_file()

    class Handler(BaseHTTPRequestHandler):
        def reply(self, body, mime="application/json", status=200):
            self.send_response(status)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' blob: data:; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.headers.get("Host") != host:
                return self.send_error(403)
            static = {"/":("index.html","text/html"), "/app.js":("app.js","text/javascript"),
                      "/app.css":("app.css","text/css")}
            if mz:
                static["/characters"] = ("characters.html", "text/html")
                static["/characters.js"] = ("characters.js", "text/javascript")
            if self.path in static:
                name, mime = static[self.path]
                return self.reply((HOME/name).read_bytes(), mime+"; charset=utf-8")
            if self.path.startswith("/thumb/"):
                try:
                    im = read(lib.data(self.path[7:]))[0]
                    im.thumbnail((140, 140))
                    out = io.BytesIO()
                    im.save(out, "PNG")
                    return self.reply(out.getvalue(), "image/png")
                except Exception:
                    pass
            self.send_error(404)

        def do_POST(self):
            if self.headers.get("Host") != host or self.headers.get("Origin") != "http://"+host:
                return self.send_error(403)
            try:
                n = int(self.headers["Content-Length"])
                if not 0 <= n <= LIMIT:
                    raise ValueError("File exceeds 32 MiB")
                body = self.rfile.read(n)
                if self.path == "/upload":
                    result = lib.add(unquote(self.headers["X-Name"]), body)
                else:
                    req = json.loads(body)
                    if self.path == "/list":
                        result = dict(items=lib.items, categories=CATEGORIES, project=lib.root.parent.name, library=str(lib.root))
                    elif mz and self.path == "/compose":
                        from modular import compose
                        result = compose(lib, req)
                    elif self.path == "/scan":
                        lib.scan()
                        result = True
                    elif self.path == "/save":
                        for key in req["ids"]:
                            lib.save(key, req["values"])
                        result = True
                    elif self.path == "/transfer":
                        result = lib.transfer(req["source"], req["ids"])
                    elif self.path == "/batch":
                        result = lib.batch(req["ids"], req.get("export") is True)
                    elif self.path == "/image":
                        data = lib.data(req["id"])
                        notes = []
                        if req.get("original"):
                            im, _, _, delay = read(data, req.get("frame", 0))
                            notes = [delay]
                        else:
                            im, notes = process(data, req["settings"])
                        out = io.BytesIO()
                        im.save(out, "PNG")
                        self.notes = notes
                        return self.reply(out.getvalue(), "image/png")
                    else:
                        raise ValueError("Unknown request")
                self.reply(json.dumps(result).encode())
            except Exception as exc:
                self.reply(json.dumps(str(exc)).encode(), status=400)

        def end_headers(self):
            if hasattr(self, "notes"):
                self.send_header("X-Notes", json.dumps(self.notes))
            super().end_headers()

    with TCPServer(("127.0.0.1", port), Handler) as server:
        host = "127.0.0.1:" + str(server.server_address[1])
        print("http://" + host, flush=True)
        server.serve_forever()
