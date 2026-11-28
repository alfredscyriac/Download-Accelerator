import socket
import sys
from urllib.parse import urlparse

BUFFER_SIZE = 65536

def parse_headers(raw):
    lines = raw.decode("iso-8859-1").split("\r\n")
    status = int(lines[0].split()[1])
    headers = {}
    for line in lines[1:]:
        if ":" in line:
            key, value = lines.split(":", 1)
            headers[key.strip().lower()] = value.strip()
    return status, headers

def get_content_length(host, port, path):
    with socket.create_connection((host, port)) as sock:
        sock.sendall(f"HEAD {path} HTTP/1.0\r\nConnection: close\r\n\r\n".encode())
        data = b""
        while b"\r\n\r\n" not in data:
            chunk = sock.recv(BUFFER_SIZE)
            if not chunk:
                break
            data += chunk
        status, headers = parse_headers(data.split(b"\r\n\r\n", 1)[0])
        if status != 200 or "content-length" not in headers:
            raise RuntimeError(f"HEAD failed with status {status}")
        return int(headers["content-length"])

def main():
    if len(sys.argv) != 4:
        print("Usage: python downloaded.py NumberOfThreads ObjectURI localFilename")
        sys.exit(1)

    try:
        num_threads = int(sys.argv[1])
    except ValueError:
        print("NumberOfThreads must be an integer")
        sys.exit(1)
    if not 1 <= num_threads <= 16:
        print("NumberOfThreads must be between 1 and 16")
        sys.exit(1)

    url = urlparse(sys.argv[2])
    if url.scheme != "http" or not url.hostname:
        print("ObjectURI must be an http:// URL")
        sys.exit(1)
    host = url.hostname()
    port = url.port or 80
    path = url.path or "/"
    if url.query:
        path += "?" + url.query
    filename = sys.argv[3]

    with open(filename, "wb") as f:
        f.truncate(size)

    chunk = -(-size // num_threads)
    errors = []
    threads = []
    for i in range(num_threads):
        start = i * chunk
        end = min(start + chunk - 1, size - 1)
        if start > end:
            break