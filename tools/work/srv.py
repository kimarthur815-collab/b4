# serves the game folder on a fixed port, nothing cached
import http.server,functools,sys
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
    def end_headers(s):
        s.send_header('Cache-Control','no-store'); s.send_header('Access-Control-Allow-Origin','*'); super().end_headers()
http.server.ThreadingHTTPServer(('127.0.0.1',int(sys.argv[2])),functools.partial(Q,directory=sys.argv[1])).serve_forever()
