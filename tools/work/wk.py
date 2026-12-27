# the engine that every iPhone browser runs on, here on a computer (WebKitGTK). what it cannot tell: the chip of a real phone, its memory, sound by ear
import os,subprocess,time,sys,json,threading,http.server,functools
from selenium import webdriver
from selenium.webdriver.webkitgtk.options import Options
from selenium.webdriver.webkitgtk.service import Service
sys.path.insert(0,'/home/claude/work')
from lib import serve
def start(w=844,h=390,extra=()):
    if subprocess.run(['pgrep','-f','Xvfb :77'],capture_output=True).returncode: subprocess.Popen(['Xvfb',':77','-screen','0','1600x1200x24'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1.5)
    e=dict(os.environ,DISPLAY=':77',LIBGL_ALWAYS_SOFTWARE='1',WEBKIT_DISABLE_SANDBOX_THIS_IS_DANGEROUS='1',NO_AT_BRIDGE='1',GDK_BACKEND='x11'); e.pop('HTTPS_PROXY',None); e.pop('https_proxy',None); e.pop('HTTP_PROXY',None); e.pop('http_proxy',None)
    o=Options(); o.binary_location='/usr/lib/x86_64-linux-gnu/webkit2gtk-4.1/MiniBrowser'; o.add_argument('--automation'); 
    for a in extra: o.add_argument(a)
    s=Service('/usr/bin/WebKitWebDriver',env=e); d=webdriver.WebKitGTK(options=o,service=s); d.set_window_size(w,h); d.set_script_timeout(300); d.set_page_load_timeout(300); return d
if __name__=='__main__':
    d=start(); d.get('data:text/html,<canvas></canvas>')
    print(d.execute_script("""const c=document.querySelector('canvas'),g=c.getContext('webgl2'); if(!g) return ['no webgl2',navigator.userAgent,innerWidth,innerHeight]; const e=g.getExtension('WEBGL_debug_renderer_info'); return [navigator.userAgent,innerWidth,innerHeight,devicePixelRatio,g.getParameter(g.VERSION),e&&g.getParameter(e.UNMASKED_RENDERER_WEBGL),g.getSupportedExtensions().join(' '),g.getParameter(g.MAX_TEXTURE_SIZE),g.getParameter(g.MAX_VARYING_VECTORS),g.getParameter(g.MAX_VERTEX_UNIFORM_VECTORS),g.getParameter(g.MAX_FRAGMENT_UNIFORM_VECTORS),g.getParameter(g.MAX_TEXTURE_IMAGE_UNITS)];""")); d.quit()
