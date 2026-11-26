"""Controlled example endpoints; no external requests."""
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlsplit, parse_qs
import json
from api.workspace import sample_call

class handler(BaseHTTPRequestHandler):
    def execute(self):
        endpoint=parse_qs(urlsplit(self.path).query).get('endpoint',[''])[0]
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<=size<=20000: raise ValueError('Invalid request size')
            body=self.rfile.read(size).decode('utf-8',errors='replace') if size else ''
            result=sample_call(endpoint,self.command,body=body)
            status,data=result['status'],result['json']
        except (ValueError,OverflowError):
            status,data=400,{'error':'Invalid sample endpoint or request.'}
        raw=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header('Content-Type','application/json; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Length',str(len(raw)))
        self.end_headers()
        if self.command!='HEAD':self.wfile.write(raw)
    do_GET=do_POST=do_PUT=do_PATCH=do_DELETE=do_HEAD=do_OPTIONS=execute
