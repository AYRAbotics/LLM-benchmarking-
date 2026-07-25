# CPU LLM Benchmarking Suite

A Python benchmarking suite designed to measure CPU and hardware performance when running local LLMs via Ollama / GGUF.

## 📌 Features & Tracked Metrics
- **Model Name & Quantization**: Tracks target model architecture (e.g. Llama 3.2 3B Instruct Q4_K_M).
- **Model Size (GB)**: Footprint size in memory/disk.
- **Load Time (s)**: Model initialization duration.
- **Time to First Token (TTFT)**: Latency before response generation starts.
- **Tokens/Second (t/s)**: Generation speed throughput.
- **Total Response Time (s)**: Duration for full output generation.
- **CPU Utilization (%)**: Average and peak CPU core usage monitored in real-time.
- **RAM Usage (GB)**: Memory usage sampling.
- **GPU Utilization (%)**: Verification of forced CPU or GPU offload status.
- **CPU Temperature (°C)**: Thermal monitoring (via Windows CIM / ThermalZone).

---

## ⚡ Prerequisites

1. **Ollama Installed**: Ensure [Ollama](https://ollama.com/) is installed and running (`ollama serve`).
2. **Python 3.10+**
3. **Python Packages**:
   ```bash
   pip install psutil requests
   ```
4. **Pull Target Model**:
   ```bash
   ollama pull llama3.2:latest
   ```

---

## 🚀 Usage

Run the benchmark script (5 iterations with prompt *"Explain the theory of relativity in exactly 500 words."*):

```bash
python benchmark.py
```

### Output Files
After completion, the benchmark suite automatically exports:
- `benchmark_results.json`: Full detailed JSON with per-run telemetry and generated text.
- `benchmark_results.csv`: Tabular CSV breakdown of all metrics.

---

## 📊 Sample Benchmark Results (Intel i7-13650HX CPU)

| Metric | Value |
|---|---|
| **Model Name** | Llama 3.2 3B Instruct |
| **Quantization** | Q4_K_M |
| **Model Size** | 2.0 GB |
| **Avg Load Time** | 1.79 s |
| **Avg Time to First Token (TTFT)** | 3977.48 ms *(warm: ~2.67 s)* |
| **Avg Tokens / Second** | 13.67 t/s |
| **Avg Total Response Time** | 46.37 s |
| **Avg CPU Utilization** | 58.08% |
| **Peak RAM Usage** | 15.32 GB |
| **GPU Utilization** | 0.04% (Forced CPU) |
| **Avg CPU Temperature** | 27.9 °C |
