import http.server,os,sys
R=sys.argv[1]
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=R,**k)
    def translate_path(s,p):
        q=p.split('?')[0].split('#')[0]
        f=super().translate_path(q)
        if not os.path.exists(f) and os.path.exists(f+'.html'): return f+'.html'
        return super().translate_path(p)
    def log_message(s,*a): pass
http.server.ThreadingHTTPServer(('127.0.0.1',8765),H).serve_forever()
