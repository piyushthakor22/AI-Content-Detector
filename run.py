import subprocess
import os
import time
import sys
import webbrowser
from http.server import HTTPServer, SimpleHTTPRequestHandler

def start_backend():
    print("🚀 Starting FastAPI Backend...")
    # Navigate to backend directory and start uvicorn
    backend_process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000", "--reload"],
        cwd=os.path.join(os.getcwd(), "backend"),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    return backend_process

def start_frontend():
    print("🌐 Starting Frontend Server...")
    frontend_dir = os.path.join(os.getcwd(), "frontend")
    os.chdir(frontend_dir)
    
    handler = SimpleHTTPRequestHandler
    server = HTTPServer(("127.0.0.1", 3000), handler)
    
    print("Frontend server started on http://127.0.0.1:3000")
    webbrowser.open("http://127.0.0.1:3000")
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()

if __name__ == "__main__":
    # Check if backend directory exists
    if not os.path.exists("backend"):
        print("❌ Backend directory not found. Make sure you are in the project root.")
        sys.exit(1)
    
    backend = start_backend()
    time.sleep(3) # Wait for server to start
    
    print("\n✅ AI Content Detection Tool is running!")
    print("Backend: http://127.0.0.1:8000")
    print("Frontend: http://127.0.0.1:3000")
    
    try:
        start_frontend()
    except KeyboardInterrupt:
        print("\n🛑 Stopping services...")
        backend.terminate()
