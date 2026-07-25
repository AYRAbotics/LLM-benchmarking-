# CPU LLM Benchmarking Suite

An automated, lightweight Python benchmarking suite designed to evaluate local Large Language Model (LLM) performance on CPU. It measures key metrics including Load Time, Time to First Token (TTFT), Generation Speed (Tokens/Second), Total Response Time, CPU Core Utilization, RAM Consumption, GPU Offload Status, and CPU Temperatures across multiple benchmark runs.

---

## 📋 Table of Contents
- [System Requirements](#system-requirements)
- [Step-by-Step Setup Guide](#step-by-step-setup-guide)
  - [1. Install Ollama](#1-install-ollama)
  - [2. Clone this Repository](#2-clone-this-repository)
  - [3. Install Python Dependencies](#3-install-python-dependencies)
  - [4. Pull the Benchmark Model](#4-pull-the-benchmark-model)
- [Running the Benchmark](#running-the-benchmark)
- [Output Files & Format](#output-files--format)
- [Baseline Benchmark Results (Intel i7-13650HX)](#baseline-benchmark-results-intel-i7-13650hx)
- [Testing & Comparing on Another Laptop](#testing--comparing-on-another-laptop)

---

## 💻 System Requirements

- **OS**: Windows 10/11, macOS, or Linux
- **Python**: Python 3.10 or higher
- **RAM**: Minimum 8 GB (16 GB recommended)
- **Disk Space**: ~3 GB free for model weights and environment

---

## 🛠️ Step-by-Step Setup Guide

### 1. Install Ollama

Ollama serves local GGUF quantizations efficiently.

- **Windows**: Download and run the installer from [ollama.com/download/windows](https://ollama.com/download/windows).
- **macOS**: Download from [ollama.com/download/mac](https://ollama.com/download/mac) or install via Homebrew:
  ```bash
  brew install ollama
  ```
- **Linux**: Run the official installation script:
  ```bash
  curl -fsSL https://ollama.com/install.sh | sh
  ```

Verify Ollama is installed and running:
```bash
ollama --version
```

---

### 2. Clone this Repository

Clone the benchmarking repository to your local directory:

```bash
git clone https://github.com/AYRAbotics/LLM-benchmarking-.git
cd LLM-benchmarking-
```

---

### 3. Install Python Dependencies

Create a virtual environment (optional but recommended) and install required Python packages:

```bash
# Optional: Create and activate virtual environment
python -m venv .venv

# On Windows:
.venv\Scripts\activate

# On macOS/Linux:
source .venv/bin/activate

# Install dependencies
pip install psutil requests
```

---

### 4. Pull the Benchmark Model

Pull the baseline model (`Llama 3.2 3B Instruct` with `Q4_K_M` quantization):

```bash
ollama pull llama3.2:latest
```

*Note: If you wish to benchmark alternative models, you can also pull:*
- `ollama pull qwen2.5:3b`
- `ollama pull mistral:7b-instruct-q4_K_M`

---

## 🚀 Running the Benchmark

Run the benchmarking script:

```bash
python benchmark.py
```

### What Happens During the Benchmark:
1. The script initializes background telemetry threads to monitor CPU %, Peak RAM, GPU %, and CPU temperature.
2. It sends the standard prompt `"Explain the theory of relativity in exactly 500 words."` to the local model.
3. The benchmark repeats for **5 full iterations** with streaming token tracking.
4. It computes summary statistics (averages, peak metrics, TTFT, t/s).
5. It exports raw metrics to JSON and CSV files and prints a summary Markdown table.

---

## 📄 Output Files & Format

After execution, two output files are created in the current directory:

1. `benchmark_results.json`: Complete JSON dataset including individual run metrics and generated texts.
2. `benchmark_results.csv`: Standard CSV table ready for spreadsheet analysis or plotting.

---

## 📊 Baseline Benchmark Results (Intel i7-13650HX)

Below are reference baseline results collected on a 13th Gen Intel Core i7-13650HX laptop (14 cores, 20 logical threads, 16 GB RAM) in forced CPU mode:

| Metric | Run 1 | Run 2 | Run 3 | Run 4 | Run 5 | **Average (Mean)** |
|---|---|---|---|---|---|---|
| **Model Name** | Llama 3.2 3B Instruct | Llama 3.2 3B Instruct | Llama 3.2 3B Instruct | Llama 3.2 3B Instruct | Llama 3.2 3B Instruct | **Llama 3.2 3B Instruct** |
| **Quantization** | Q4_K_M | Q4_K_M | Q4_K_M | Q4_K_M | Q4_K_M | **Q4_K_M** |
| **Model Size** | 2.00 GB | 2.00 GB | 2.00 GB | 2.00 GB | 2.00 GB | **2.00 GB** |
| **Load Time** | 6.80 s | 0.50 s | 0.55 s | 0.54 s | 0.54 s | **1.79 s** |
| **Time to First Token (TTFT)** | 9180.6 ms | 2641.8 ms | 2686.9 ms | 2677.2 ms | 2700.9 ms | **3977.48 ms** *(warm: ~2.67s)* |
| **Tokens / Second** | 13.70 t/s | 13.67 t/s | 13.70 t/s | 13.49 t/s | 13.78 t/s | **13.67 t/s** |
| **Total Response Time** | 49.09 s | 49.76 s | 44.04 s | 45.86 s | 43.10 s | **46.37 s** |
| **Avg CPU Utilization** | 53.4% | 59.2% | 59.2% | 60.3% | 58.3% | **58.08%** |
| **Peak RAM Usage** | 15.49 GB | 15.22 GB | 15.29 GB | 15.32 GB | 15.26 GB | **15.32 GB** |
| **GPU Utilization** | 0.0% | 0.0% | 0.0% | 0.2% | 0.0% | **0.04%** *(Forced CPU)* |
| **CPU Temperature** | 27.9 °C | 27.9 °C | 27.9 °C | 27.9 °C | 27.9 °C | **27.9 °C** |

---

## 🔄 Testing & Comparing on Another Laptop

1. Follow the [Step-by-Step Setup Guide](#step-by-step-setup-guide) on your target machine.
2. Execute `python benchmark.py`.
3. Compare the generated `benchmark_results.csv` against the baseline table above to evaluate relative CPU inference efficiency, TTFT latency, and thermal performance across different laptop processors.
