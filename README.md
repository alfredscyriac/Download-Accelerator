# Download Accelerator

- Python's `socket` module allows HTTP requests to be sent over a TCP connection without a `requests` library

## How the accelerator works:
1. Asks the server how big the file is
2. Split the file into byte ranges, each byte range being assigned to one thread
3. Each thread downloads its own range and writes it into the right spot in one shared local file

## Usage:
```shell
python3 downloader.py <NumberOfThreads> <ObjectURI> <localFileName>
```
- `sys.argv[0]` is the script name
- For this project the design decision was that there can be anywhere between 1 and 16 threads which is relevant for `sys.argv[1]`
- `sys.argv[2]` gets split
- Example: `http://www.textfiles.com/art/cowz.txt` splits into:
  - host = www.textfiles.com
  - path = /art/cowz.txt
  - port = None so our `or 80` supplies the default
  - The socket needs the host and port, the http request needs the path, thats why the url has to be split

## `get_content_length` function
- `.encode()` turns the string into bytes since sockets only send bytes
- we utilize a while loop because one recv might not return the full header so we keep receiving until we see the blank line (\r\n\r\n)
- We use a `HEAD` request opposed to a `GET` so we only get the header making this a cheap way to learn stictly the size of what we will download
- the `parse_header()` function maes the reply into something usable