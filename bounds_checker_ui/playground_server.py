import http.server
import socketserver
import json
import urllib.parse
import subprocess
import tempfile
import os
import glob

PORT = 8000
TEST_DIR = os.path.expanduser("~/llvm-project/flang/test/Semantics/array-bounds/")
FLANG_CMD = os.path.expanduser("~/llvm-project/build/bin/flang-23")

class PlaygroundHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/testcases':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            
            files = sorted(glob.glob(os.path.join(TEST_DIR, "test*.f90")))
            basenames = [os.path.basename(f) for f in files]
            self.wfile.write(json.dumps(basenames).encode())
            return
            
        if self.path.startswith('/testcase/'):
            filename = urllib.parse.unquote(self.path[len('/testcase/'):])
            filepath = os.path.join(TEST_DIR, filename)
            if os.path.exists(filepath) and filepath.startswith(TEST_DIR):
                self.send_response(200)
                self.send_header('Content-type', 'text/plain')
                self.end_headers()
                with open(filepath, 'r') as f:
                    self.wfile.write(f.read().encode())
                return
            else:
                self.send_response(404)
                self.end_headers()
                return
                
        # Fallback to default static file serving for index.html etc.
        super().do_GET()

    def do_POST(self):
        if self.path == '/compile':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length).decode('utf-8')
            
            try:
                req = json.loads(post_data)
                code = req.get('code', '')
            except json.JSONDecodeError:
                self.send_response(400)
                self.end_headers()
                return

            with tempfile.NamedTemporaryFile(suffix=".f90", delete=False) as temp_file:
                temp_file.write(code.encode('utf-8'))
                temp_filename = temp_file.name

            try:
                cmd = [FLANG_CMD, "-fc1", "-fsyntax-only", temp_filename]
                result = subprocess.run(cmd, capture_output=True, text=True)
                
                output = result.stderr if result.stderr else result.stdout
                output = output.replace(temp_filename, "playground.f90")
                
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"output": output, "returncode": result.returncode}).encode())
            finally:
                if os.path.exists(temp_filename):
                    os.remove(temp_filename)
        else:
            self.send_response(404)
            self.end_headers()

socketserver.TCPServer.allow_reuse_address = True
with socketserver.TCPServer(("", PORT), PlaygroundHandler) as httpd:
    print(f"Serving at http://localhost:{PORT}")
    httpd.serve_forever()
