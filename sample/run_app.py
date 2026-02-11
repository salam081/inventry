import webview
import threading
import time
import os
import sys
import socket
from pathlib import Path

# Django setup
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pos.settings')

def find_free_port():
    """Find a free port to run Django on"""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(('', 0))
        s.listen(1)
        port = s.getsockname()[1]
    return port

def run_django_server(port):
    """Run Django development server"""
    import django
    from django.core.management import execute_from_command_line
    
    django.setup()
    
    # Run migrations
    print("Running migrations...")
    execute_from_command_line(['manage.py', 'migrate', '--noinput'])
    
    # Create superuser if it doesn't exist
    from django.contrib.auth.models import User
    if not User.objects.filter(username='admin').exists():
        print("Creating default admin user...")
        User.objects.create_superuser('admin', 'admin@pos.com', 'admin123')
        print("Default credentials: username='admin', password='admin123'")
    
    # Start server
    print(f"Starting Django server on port {port}...")
    execute_from_command_line(['manage.py', 'runserver', f'127.0.0.1:{port}', '--noreload'])

def start_app():
    """Start the desktop application"""
    # Get the project directory
    base_dir = Path(__file__).resolve().parent
    os.chdir(base_dir)
    
    # Find a free port
    port = find_free_port()
    url = f'http://127.0.0.1:{port}'
    
    # Start Django server in a separate thread
    server_thread = threading.Thread(target=run_django_server, args=(port,), daemon=True)
    server_thread.start()
    
    # Wait for server to start
    print("Waiting for server to start...")
    time.sleep(3)
    
    # Create and start the desktop window
    window = webview.create_window(
        title='Inventory System',
        url=url,
        width=1400,
        height=900,
        resizable=True,
        fullscreen=False,
        min_size=(1000, 700)
    )
    
    print("Starting desktop application...")
    webview.start()

if __name__ == '__main__':
    start_app()