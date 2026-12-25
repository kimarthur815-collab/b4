import asyncio, http.server, threading, functools, os, sys, time, json
from playwright.async_api import async_playwright
ROOT=os.environ.get('ROOT','/home/claude/b4-no-exit')
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
    def end_headers(s):
        s.send_header('Cache-Control','no-store'); super().end_headers()
def serve(root=ROOT):
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=root)); threading.Thread(target=srv.serve_forever,daemon=True).start(); return srv.server_port
ARGS=['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--autoplay-policy=no-user-gesture-required']
async def browser(p): return await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=ARGS)
