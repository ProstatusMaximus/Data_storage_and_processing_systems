#!/usr/bin/env python3
"""Local read-only psql console for genuine browser screenshots of SQL output."""
import html
from http.server import BaseHTTPRequestHandler, HTTPServer
import re
import subprocess
from pathlib import Path
from export_results import CONNECTION, ROOT


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        match = re.fullmatch(r'/q/(0[1-9]|1[01])', self.path)
        if not match:
            self.send_error(404)
            return
        n = match.group(1)
        command = ['psql', '-X', '-v', 'ON_ERROR_STOP=1', '-P', 'pager=off',
                   *CONNECTION, '-f', f'sql/previews/q{n}.psql']
        result = subprocess.run(command, cwd=ROOT, check=True, text=True, capture_output=True)
        body = f'''<!doctype html><html><head><meta charset="utf-8">
<title>HW 01 | psql Q{n}</title><style>
*{{box-sizing:border-box}}html,body{{margin:0;background:#111827;color:#edf2f7}}
body{{padding:24px;font-family:Menlo,monospace;font-size:14px}}
header{{color:#93c5fd;font-size:15px;margin-bottom:20px}}
pre{{font-size:14px;line-height:1.65;margin:0;white-space:pre}}
.command{{color:#a7f3d0;margin-bottom:16px}}
</style></head><body><header>PostgreSQL 16.13 · local psql console · HW 01</header>
<pre class="command">$ psql -d hw01 -f sql/previews/q{n}.psql</pre>
<pre>{html.escape(result.stdout)}</pre></body></html>'''
        data = body.encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == '__main__':
    print('Read-only PostgreSQL console at http://127.0.0.1:8765/q/01', flush=True)
    HTTPServer(('127.0.0.1', 8765), Handler).serve_forever()
