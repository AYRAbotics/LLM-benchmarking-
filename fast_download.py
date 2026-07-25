import os
import sys
import time
import requests
from concurrent.futures import ThreadPoolExecutor

URL = "https://huggingface.co/bartowski/Llama-3.2-3B-Instruct-GGUF/resolve/main/Llama-3.2-3B-Instruct-Q4_K_M.gguf"
OUTPUT_FILE = "Llama-3.2-3B-Instruct-Q4_K_M.gguf"
NUM_THREADS = 16

def download_chunk(start, end, chunk_id, file_name):
    headers = {"Range": f"bytes={start}-{end}"}
    r = requests.get(URL, headers=headers, stream=True)
    chunk_filename = f"{file_name}.part{chunk_id}"
    with open(chunk_filename, "wb") as f:
        for chunk in r.iter_content(chunk_size=1024*1024):
            if chunk:
                f.write(chunk)
    return chunk_id, chunk_filename

def main():
    print(f"Checking URL content length: {URL}")
    r = requests.head(URL, allow_redirects=True)
    total_size = int(r.headers.get("content-length", 0))
    print(f"Total file size: {total_size / (1024*1024):.2f} MB ({total_size} bytes)")
    
    if total_size == 0:
        print("Failed to get file size.")
        return

    chunk_size = total_size // NUM_THREADS
    futures = []
    start_time = time.time()
    
    with ThreadPoolExecutor(max_workers=NUM_THREADS) as executor:
        for i in range(NUM_THREADS):
            start = i * chunk_size
            end = total_size - 1 if i == NUM_THREADS - 1 else (i + 1) * chunk_size - 1
            futures.append(executor.submit(download_chunk, start, end, i, OUTPUT_FILE))

    parts = [f.result() for f in futures]
    parts.sort(key=lambda x: x[0])
    
    print("Combining chunks...")
    with open(OUTPUT_FILE, "wb") as outfile:
        for _, part_filename in parts:
            with open(part_filename, "rb") as infile:
                outfile.write(infile.read())
            os.remove(part_filename)

    elapsed = time.time() - start_time
    actual_size = os.path.getsize(OUTPUT_FILE)
    print(f"Download complete: {actual_size / (1024*1024):.2f} MB in {elapsed:.2f} seconds ({actual_size / (1024*1024) / elapsed:.2f} MB/s)")

if __name__ == "__main__":
    main()
