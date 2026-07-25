import time
import json
import csv
import subprocess
import threading
import requests
import psutil
import sys

OLLAMA_API_URL = "http://localhost:11434/api/generate"
MODEL_TAG = "llama3.2:latest"
DISPLAY_MODEL_NAME = "Llama 3.2 3B Instruct"
QUANTIZATION = "Q4_K_M"
PROMPT = "Explain the theory of relativity in exactly 500 words."
NUM_RUNS = 5

def get_cpu_temp():
    try:
        res = subprocess.run(
            ['powershell', '-Command', 'Get-CimInstance -ClassName Win32_PerfFormattedData_Counters_ThermalZoneInformation -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Temperature'],
            capture_output=True, text=True, timeout=3
        )
        if res.stdout.strip():
            val = float(res.stdout.strip().split()[0])
            return round(val - 273.15, 1)
    except Exception:
        pass
    return None

def get_gpu_utilization():
    try:
        res = subprocess.run(
            ['nvidia-smi', '--query-gpu=utilization.gpu,memory.used', '--format=csv,noheader,nounits'],
            capture_output=True, text=True, timeout=3
        )
        if res.stdout.strip():
            parts = res.stdout.strip().split(',')
            return float(parts[0].strip()), float(parts[1].strip())
    except Exception:
        pass
    return 0.0, 0.0

def get_model_size_gb(model_tag):
    try:
        res = subprocess.run(['ollama', 'list'], capture_output=True, text=True)
        for line in res.stdout.splitlines():
            if 'llama3.2' in line or model_tag in line:
                parts = line.split()
                for p in parts:
                    if 'GB' in p or 'MB' in p:
                        if 'GB' in p:
                            return float(p.replace('GB', '').strip())
                        elif 'MB' in p:
                            return float(p.replace('MB', '').strip()) / 1024.0
    except Exception:
        pass
    return 2.0

class SystemMonitor(threading.Thread):
    def __init__(self, interval=0.1):
        super().__init__()
        self.interval = interval
        self.stop_requested = False
        self.cpu_samples = []
        self.ram_samples_mb = []
        self.gpu_samples = []
        self.temp_samples = []

    def run(self):
        psutil.cpu_percent(interval=None)
        while not self.stop_requested:
            self.cpu_samples.append(psutil.cpu_percent(interval=None))
            ram = psutil.virtual_memory()
            self.ram_samples_mb.append(ram.used / (1024 * 1024))
            
            gpu_u, _ = get_gpu_utilization()
            self.gpu_samples.append(gpu_u)
            
            temp = get_cpu_temp()
            if temp is not None:
                self.temp_samples.append(temp)
                
            time.sleep(self.interval)

    def stop(self):
        self.stop_requested = True

    def get_stats(self):
        avg_cpu = sum(self.cpu_samples) / len(self.cpu_samples) if self.cpu_samples else 0.0
        peak_cpu = max(self.cpu_samples) if self.cpu_samples else 0.0
        avg_ram_gb = (sum(self.ram_samples_mb) / len(self.ram_samples_mb)) / 1024 if self.ram_samples_mb else 0.0
        peak_ram_gb = max(self.ram_samples_mb) / 1024 if self.ram_samples_mb else 0.0
        avg_gpu = sum(self.gpu_samples) / len(self.gpu_samples) if self.gpu_samples else 0.0
        avg_temp = sum(self.temp_samples) / len(self.temp_samples) if self.temp_samples else None
        
        return {
            "avg_cpu_pct": round(avg_cpu, 1),
            "peak_cpu_pct": round(peak_cpu, 1),
            "avg_ram_gb": round(avg_ram_gb, 2),
            "peak_ram_gb": round(peak_ram_gb, 2),
            "avg_gpu_pct": round(avg_gpu, 1),
            "avg_cpu_temp_c": round(avg_temp, 1) if avg_temp is not None else "N/A"
        }

def run_benchmark_single(run_idx):
    print(f"\n--- Starting Run {run_idx}/{NUM_RUNS} ---")
    
    payload = {
        "model": MODEL_TAG,
        "prompt": PROMPT,
        "stream": True,
        "options": {
            "num_gpu": 0,  # Explicitly run on CPU
            "temperature": 0.7
        }
    }
    
    monitor = SystemMonitor(interval=0.1)
    monitor.start()
    
    start_time = time.perf_counter()
    first_token_time = None
    generated_text = ""
    token_count = 0
    final_stats = {}
    
    try:
        response = requests.post(OLLAMA_API_URL, json=payload, stream=True, timeout=120)
        for line in response.iter_lines():
            if line:
                chunk = json.loads(line.decode('utf-8'))
                if not first_token_time and chunk.get("response"):
                    first_token_time = time.perf_counter()
                
                if chunk.get("response"):
                    generated_text += chunk["response"]
                    token_count += 1
                
                if chunk.get("done"):
                    final_stats = chunk
                    
    except Exception as e:
        print(f"Error during run {run_idx}: {e}")
    finally:
        end_time = time.perf_counter()
        monitor.stop()
        monitor.join()

    sys_stats = monitor.get_stats()
    
    total_time_wall = end_time - start_time
    ttft_wall = (first_token_time - start_time) if first_token_time else total_time_wall
    
    # Server side metrics if available
    load_duration_s = final_stats.get("load_duration", 0) / 1e9
    total_duration_s = final_stats.get("total_duration", 0) / 1e9
    eval_count = final_stats.get("eval_count", token_count)
    eval_duration_s = final_stats.get("eval_duration", 0) / 1e9
    
    tps = eval_count / eval_duration_s if eval_duration_s > 0 else (eval_count / (total_time_wall - ttft_wall) if total_time_wall > ttft_wall else 0)
    
    result = {
        "run": run_idx,
        "model_name": DISPLAY_MODEL_NAME,
        "quantization": QUANTIZATION,
        "model_size_gb": get_model_size_gb(MODEL_TAG),
        "load_time_s": round(load_duration_s, 3),
        "ttft_ms": round(ttft_wall * 1000, 1),
        "tokens_per_sec": round(tps, 2),
        "total_tokens": eval_count,
        "total_response_time_s": round(total_duration_s if total_duration_s > 0 else total_time_wall, 3),
        "cpu_util_avg_pct": sys_stats["avg_cpu_pct"],
        "cpu_util_peak_pct": sys_stats["peak_cpu_pct"],
        "ram_usage_avg_gb": sys_stats["avg_ram_gb"],
        "ram_usage_peak_gb": sys_stats["peak_ram_gb"],
        "gpu_util_avg_pct": sys_stats["avg_gpu_pct"],
        "cpu_temp_c": sys_stats["avg_cpu_temp_c"],
        "generated_text": generated_text
    }
    
    print(f"Run {run_idx} complete: TTFT={result['ttft_ms']}ms | Speed={result['tokens_per_sec']} t/s | Total={result['total_response_time_s']}s | CPU Avg={result['cpu_util_avg_pct']}% | RAM Peak={result['ram_usage_peak_gb']}GB")
    return result

def main():
    print(f"==================================================")
    print(f" CPU LLM Benchmarking Suite")
    print(f" Model: {DISPLAY_MODEL_NAME} ({QUANTIZATION})")
    print(f" Prompt: '{PROMPT}'")
    print(f" Iterations: {NUM_RUNS}")
    print(f"==================================================")

    results = []
    for i in range(1, NUM_RUNS + 1):
        res = run_benchmark_single(i)
        results.append(res)
        time.sleep(2) # Cooldown between runs

    # Summary calculations
    def avg(key):
        vals = [r[key] for r in results if isinstance(r[key], (int, float))]
        return round(sum(vals) / len(vals), 2) if vals else "N/A"

    def fmt_val(v):
        return f"{v}" if v != "N/A" else "N/A"

    summary = {
        "model_name": DISPLAY_MODEL_NAME,
        "quantization": QUANTIZATION,
        "model_size_gb": results[0]["model_size_gb"],
        "avg_load_time_s": avg("load_time_s"),
        "avg_ttft_ms": avg("ttft_ms"),
        "avg_tokens_per_sec": avg("tokens_per_sec"),
        "avg_total_response_time_s": avg("total_response_time_s"),
        "avg_cpu_util_pct": avg("cpu_util_avg_pct"),
        "avg_ram_usage_gb": avg("ram_usage_peak_gb"),
        "avg_gpu_util_pct": avg("gpu_util_avg_pct"),
        "avg_cpu_temp_c": avg("cpu_temp_c")
    }

    # Output JSON
    output_data = {
        "summary": summary,
        "runs": results
    }
    with open("benchmark_results.json", "w", encoding="utf-8") as f:
        json.dump(output_data, f, indent=2)
    print("\nSaved raw results to benchmark_results.json")

    # Output CSV
    fieldnames = [
        "run", "model_name", "quantization", "model_size_gb", "load_time_s",
        "ttft_ms", "tokens_per_sec", "total_tokens", "total_response_time_s",
        "cpu_util_avg_pct", "cpu_util_peak_pct", "ram_usage_avg_gb", "ram_usage_peak_gb",
        "gpu_util_avg_pct", "cpu_temp_c"
    ]
    with open("benchmark_results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in results:
            row = {k: r[k] for k in fieldnames}
            writer.writerow(row)
    print("Saved raw results to benchmark_results.csv")

    # Print Markdown Table
    print("\n### Benchmark Results Summary (5 Runs Average)\n")
    print("| Metric | Value |")
    print("|---|---|")
    print(f"| **Model Name** | {summary['model_name']} |")
    print(f"| **Quantization** | {summary['quantization']} |")
    print(f"| **Model Size** | {summary['model_size_gb']} GB |")
    print(f"| **Avg Load Time** | {summary['avg_load_time_s']} s |")
    print(f"| **Avg Time to First Token (TTFT)** | {summary['avg_ttft_ms']} ms |")
    print(f"| **Avg Tokens / Second** | {summary['avg_tokens_per_sec']} t/s |")
    print(f"| **Avg Total Response Time** | {summary['avg_total_response_time_s']} s |")
    print(f"| **Avg CPU Utilization** | {summary['avg_cpu_util_pct']}% |")
    print(f"| **Peak RAM Usage** | {summary['avg_ram_usage_gb']} GB |")
    print(f"| **GPU Utilization** | {summary['avg_gpu_util_pct']}% |")
    print(f"| **Avg CPU Temperature** | {fmt_val(summary['avg_cpu_temp_c'])} °C |")

if __name__ == "__main__":
    main()
