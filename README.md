# PQC benchmark — findings

This folder compares classical and post-quantum cryptographic algorithms using the script [`benchmark.py`](benchmark.py). Results are judged against simplified **Operational Technology (OT)** limits inspired by IEC 62443–style reasoning in the coursework script: average key-generation time must stay at or below **10 ms**, and sampled process RSS growth must stay at or below **256 KB** (both are modeling choices, not a full standard compliance check).

Each algorithm is exercised **100 times**; timings use `time.perf_counter()`. Outputs are **`PQC_Benchmark_Results.csv`** and **`Graph1_*.png` … `Graph5_*.png`**.

---

## Environment (run used for documented results)

| Item | Value |
|------|--------|
| Platform | Windows 10 (64-bit) |
| Python | 3.10 |
| Dependencies | Virtual environment `.venv`; see [`requirements.txt`](requirements.txt) |
| PQC library | `liboqs-python` (Open Quantum Safe algorithms via `import oqs`) |

### Setup

```powershell
cd "E:\Downloads\InfoSecProject - Copy\PQC_Benchmark"
python -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt
.\.venv\Scripts\python.exe benchmark.py
```


## Measured results (this run — 2026-05-03)

| Algorithm | Type | Avg keygen (ms) | Public key (B) | Private key (B) | Memory Δ (KB) | Quantum safe | OT viable (script rules) |
|-----------|------|-----------------|----------------|-----------------|----------------|--------------|---------------------------|
| RSA-2048 | Classical | 98.81 | 294 | 1,218 | 1,560 | No | **NOT VIABLE** |
| ECC-256 (P-256) | Classical | 0.03 | 65 | 121 | 300 | No | **BORDERLINE** |
| Kyber-512 | PQC lattice | 0.79 | 800 | 1,632 | 164 | Yes | **VIABLE** |
| Dilithium2 | PQC lattice | 1.01 | 1,312 | 2,528 | 68 | Yes | **VIABLE** |
| SPHINCS+ (SHA2-128f-simple) | PQC hash | 10.30 | 32 | 64 | 84 | Yes | **BORDERLINE** |
| Falcon-512 | PQC lattice | 58.75 | 897 | 1,281 | 140 | Yes | **NOT VIABLE** |

_Source: [`PQC_Benchmark_Results.csv`](PQC_Benchmark_Results.csv)_

---

## Findings (interpretation)

1. **Kyber-512 and Dilithium2** meet both scripted latency and memory gates and are flagged **VIABLE** for this naive OT suitability screen. Among tested schemes, they offer the strongest balance here for quantum-resistant **KEM** (Kyber) and **signature** key generation latency under the same toy thresholds.

2. **RSA-2048** fails badly on latency and on the coarse RSS delta used in the script (**NOT VIABLE**). Even as a baseline “classical” reference, average key-generation time is orders of magnitude above the 10 ms line.

3. **ECC P-256** has very fast key generation but **BORDERLINE** overall because the sampled **memory Δ (≈300 KB)** exceeds the 256 KB cap. Interpret with care: RSS deltas include allocator and library overhead; a production assessment would separate peak heap from steady-state footprint.

4. **SPHINCS+** averages **just above** the 10 ms keygen cutoff → **BORDERLINE**. Small hardware or jitter changes could push it below or further above that line.

5. **Falcon-512** has comparatively **expensive key generation** in this harness (**NOT VIABLE** versus the strict 10 ms keygen rule), despite modest key sizes relative to Dilithium.

6. **Quantum readiness vs OT proxy.** Only PQC schemes are quantum-safe in the migration sense; **ECC and RSA remain “NO” on quantum safety** regardless of viability under this latency/memory proxy.

Generated plots **`Graph1_KeyGenTime.png`**, **`Graph2_PublicKeySize.png`**, **`Graph3_MemoryUsage.png`**, **`Graph4_OTViability.png`**, and **`Graph5_Combined.png`** visualize timing, key sizes, memory, and the aggregated viability mix for this run.

---

## Limitations

- **Not a full IEC 62443 audit** — thresholds and metrics are educational simplifications.
- **Single machine, 100 iterations** — numbers will shift with CPU load, power settings, and library builds.
- **Memory metric** is process RSS before/after blocks of work, not guaranteed peak stack/heap for embedded firmware.
