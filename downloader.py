import socket
import sys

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