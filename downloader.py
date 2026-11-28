import socket
import sys
import threading
import time
from urllib.parse import urlparse

BUFFER_SIZE = 65536


def parse_headers(raw):
    lines = raw.decode("iso-8859-1").split("\r\n")
    status = int(lines[0].split()[1])
    headers = {}
    for line in lines[1:]:
        if ":" in line:
            key, value = line.split(":", 1)
            headers[key.strip().lower()] = value.strip()
    return status, headers


def get_content_length(host, port, path):
    with socket.create_connection((host, port)) as sock:
        print("Connected to the server...")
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


def download_range(host, port, path, start, end, filename, errors):
    try:
        request = (
            f"GET {path} HTTP/1.0\r\n"
            f"Range: bytes={start}-{end}\r\n"
            f"Connection: close\r\n\r\n"
        )
        with socket.create_connection((host, port)) as sock, open(filename, "r+b") as out:
            sock.sendall(request.encode())
            buffer = b""
            while b"\r\n\r\n" not in buffer:
                chunk = sock.recv(BUFFER_SIZE)
                if not chunk:
                    raise RuntimeError("connection closed before headers ended")
                buffer += chunk
            raw_headers, body = buffer.split(b"\r\n\r\n", 1)
            status, _ = parse_headers(raw_headers)
            if status != 206:
                raise RuntimeError(f"expected 206, got {status}")
            out.seek(start)
            expected = end - start + 1
            received = 0
            while True:
                if body:
                    body = body[: expected - received]
                    out.write(body)
                    received += len(body)
                if received >= expected:
                    break
                body = sock.recv(BUFFER_SIZE)
                if not body:
                    break
            if received != expected:
                raise RuntimeError(f"got {received} of {expected} bytes")
    except Exception as e:
        errors.append(f"bytes {start}-{end}: {e}")


def main():
    if len(sys.argv) != 4:
        print("Usage: python downloader.py NumberOfThreads ObjectURI localFilename")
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
    host = url.hostname
    port = url.port or 80
    path = url.path or "/"
    if url.query:
        path += "?" + url.query
    filename = sys.argv[3]

    start_time = time.time()
    try:
        ip = socket.gethostbyname(host)
        print(f"The IP address of {host} is {ip}")
        size = get_content_length(ip, port, path)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
    print(f"FileSize:  {size}")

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
        print((ip, port), path, start, end)
        t = threading.Thread(
            target=download_range,
            args=(ip, port, path, start, end, filename, errors),
        )
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    if errors:
        for e in errors:
            print(f"Error: {e}")
        sys.exit(1)
    print("Main thread terminating...")
    print(f"Total time to download the object: {time.time() - start_time:.2f} secs")


if __name__ == "__main__":
    main()