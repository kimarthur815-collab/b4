# unpacks the pictures of the telephones (ASTC), so that a browser without them can show what a telephone shows: POST /?w=&h=&b= with the blocks -> RGBA
import http.server,urllib.parse,threading,numpy as np,astc_encoder as ae
C={}; L=threading.Lock()
class S(http.server.BaseHTTPRequestHandler):
    def log_message(s,*a): pass
    def _h(s,n): s.send_response(200); s.send_header('Access-Control-Allow-Origin','*'); s.send_header('Access-Control-Allow-Headers','*'); s.send_header('Access-Control-Allow-Private-Network','true'); s.send_header('Content-Length',str(n)); s.end_headers()
    def do_OPTIONS(s): s._h(0)
    def do_GET(s): s._h(2); s.wfile.write(b'ok')
    def do_POST(s):
        q=urllib.parse.parse_qs(urllib.parse.urlparse(s.path).query); w,h,b=(int(q[k][0]) for k in 'whb'); d=s.rfile.read(int(s.headers['Content-Length']))
        with L:
            if b not in C: C[b]=ae.ASTCContext(ae.ASTCConfig(ae.ASTCProfile.LDR,b,b,1,10.))
            im=ae.ASTCImage(ae.ASTCType.U8,w,h,1); C[b].decompress(d,im,ae.ASTCSwizzle.from_str('RGBA')); o=bytes(im.data)
        assert len(o)==w*h*4,(len(o),w,h); s._h(len(o)); s.wfile.write(o)
http.server.ThreadingHTTPServer(('127.0.0.1',8110),S).serve_forever()
