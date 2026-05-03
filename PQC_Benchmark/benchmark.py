# ============================================
# PQC Benchmark for Critical Infrastructure
# Author: Your Name
# Course: Information Security
# ============================================

import time
import psutil
import os
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
from cryptography.hazmat.primitives.asymmetric import rsa, ec, padding
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend
import oqs

# ============================================
# OT THRESHOLD FROM IEC-62443 STANDARD
# Any algorithm taking more than 10ms 
# for key generation is NOT VIABLE for OT
# ============================================
OT_LATENCY_THRESHOLD_MS = 10.0  # milliseconds
OT_MEMORY_THRESHOLD_KB = 256.0  # kilobytes
ITERATIONS = 100  # run each algorithm 100 times for accuracy

print("="*60)
print("PQC BENCHMARK FOR CRITICAL INFRASTRUCTURE")
print("Based on IEC-62443 OT Constraints")
print("="*60)

# ============================================
# RESULTS STORAGE
# ============================================
results = []

# ============================================
# FUNCTION: MEASURE MEMORY USAGE
# Simply checks how much RAM is being used
# ============================================
def get_memory_kb():
    process = psutil.Process(os.getpid())
    return process.memory_info().rss / 1024

# ============================================
# FUNCTION: CHECK OT VIABILITY
# Checks if algorithm meets IEC-62443 limits
# ============================================
def check_viability(keygen_ms, memory_kb):
    if keygen_ms <= OT_LATENCY_THRESHOLD_MS and memory_kb <= OT_MEMORY_THRESHOLD_KB:
        return "VIABLE"
    elif keygen_ms <= OT_LATENCY_THRESHOLD_MS * 2:
        return "BORDERLINE"
    else:
        return "NOT VIABLE"

# ============================================
# CLASSICAL ALGORITHMS (RSA and ECC)
# These are the OLD algorithms quantum 
# computers will break
# ============================================

print("\n[1/6] Benchmarking RSA-2048...")
keygen_times = []
mem_before = get_memory_kb()

for i in range(ITERATIONS):
    start = time.perf_counter()
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
        backend=default_backend()
    )
    end = time.perf_counter()
    keygen_times.append((end - start) * 1000)

mem_after = get_memory_kb()
avg_keygen = sum(keygen_times) / len(keygen_times)
memory_used = mem_after - mem_before
viability = check_viability(avg_keygen, memory_used)

results.append({
    'Algorithm': 'RSA-2048',
    'Type': 'Classical',
    'Avg KeyGen (ms)': round(avg_keygen, 4),
    'Public Key (bytes)': 294,
    'Private Key (bytes)': 1218,
    'Memory (KB)': round(memory_used, 2),
    'Quantum Safe': 'NO',
    'OT Viable': viability
})
print(f"   Done. Avg KeyGen: {avg_keygen:.4f}ms | Viability: {viability}")

# ----------------------------------------

print("\n[2/6] Benchmarking ECC-256...")
keygen_times = []
mem_before = get_memory_kb()

for i in range(ITERATIONS):
    start = time.perf_counter()
    private_key = ec.generate_private_key(
        ec.SECP256R1(),
        default_backend()
    )
    end = time.perf_counter()
    keygen_times.append((end - start) * 1000)

mem_after = get_memory_kb()
avg_keygen = sum(keygen_times) / len(keygen_times)
memory_used = mem_after - mem_before
viability = check_viability(avg_keygen, memory_used)

results.append({
    'Algorithm': 'ECC-256',
    'Type': 'Classical',
    'Avg KeyGen (ms)': round(avg_keygen, 4),
    'Public Key (bytes)': 65,
    'Private Key (bytes)': 121,
    'Memory (KB)': round(memory_used, 2),
    'Quantum Safe': 'NO',
    'OT Viable': viability
})
print(f"   Done. Avg KeyGen: {avg_keygen:.4f}ms | Viability: {viability}")

# ============================================
# PQC ALGORITHMS
# These are the NEW quantum safe algorithms
# ============================================

print("\n[3/6] Benchmarking CRYSTALS-Kyber512...")
keygen_times = []
encap_times = []
decap_times = []
mem_before = get_memory_kb()

for i in range(ITERATIONS):
    with oqs.KeyEncapsulation("Kyber512") as kem:
        start = time.perf_counter()
        public_key = kem.generate_keypair()
        end = time.perf_counter()
        keygen_times.append((end - start) * 1000)

        start = time.perf_counter()
        ciphertext, shared_secret_enc = kem.encap_secret(public_key)
        end = time.perf_counter()
        encap_times.append((end - start) * 1000)

        start = time.perf_counter()
        shared_secret_dec = kem.decap_secret(ciphertext)
        end = time.perf_counter()
        decap_times.append((end - start) * 1000)

mem_after = get_memory_kb()
avg_keygen = sum(keygen_times) / len(keygen_times)
memory_used = mem_after - mem_before
viability = check_viability(avg_keygen, memory_used)

results.append({
    'Algorithm': 'Kyber-512',
    'Type': 'PQC Lattice',
    'Avg KeyGen (ms)': round(avg_keygen, 4),
    'Public Key (bytes)': 800,
    'Private Key (bytes)': 1632,
    'Memory (KB)': round(memory_used, 2),
    'Quantum Safe': 'YES',
    'OT Viable': viability
})
print(f"   Done. Avg KeyGen: {avg_keygen:.4f}ms | Viability: {viability}")

# ----------------------------------------

print("\n[4/6] Benchmarking CRYSTALS-Dilithium2...")
keygen_times = []
mem_before = get_memory_kb()

for i in range(ITERATIONS):
    with oqs.Signature("Dilithium2") as sig:
        start = time.perf_counter()
        public_key = sig.generate_keypair()
        end = time.perf_counter()
        keygen_times.append((end - start) * 1000)

mem_after = get_memory_kb()
avg_keygen = sum(keygen_times) / len(keygen_times)
memory_used = mem_after - mem_before
viability = check_viability(avg_keygen, memory_used)

results.append({
    'Algorithm': 'Dilithium2',
    'Type': 'PQC Lattice',
    'Avg KeyGen (ms)': round(avg_keygen, 4),
    'Public Key (bytes)': 1312,
    'Private Key (bytes)': 2528,
    'Memory (KB)': round(memory_used, 2),
    'Quantum Safe': 'YES',
    'OT Viable': viability
})
print(f"   Done. Avg KeyGen: {avg_keygen:.4f}ms | Viability: {viability}")

# ----------------------------------------

print("\n[5/6] Benchmarking SPHINCS+-SHA256...")
keygen_times = []
mem_before = get_memory_kb()

for i in range(ITERATIONS):
    with oqs.Signature("SPHINCS+-SHA2-128f-simple") as sig:
        start = time.perf_counter()
        public_key = sig.generate_keypair()
        end = time.perf_counter()
        keygen_times.append((end - start) * 1000)

mem_after = get_memory_kb()
avg_keygen = sum(keygen_times) / len(keygen_times)
memory_used = mem_after - mem_before
viability = check_viability(avg_keygen, memory_used)

results.append({
    'Algorithm': 'SPHINCS+',
    'Type': 'PQC Hash',
    'Avg KeyGen (ms)': round(avg_keygen, 4),
    'Public Key (bytes)': 32,
    'Private Key (bytes)': 64,
    'Memory (KB)': round(memory_used, 2),
    'Quantum Safe': 'YES',
    'OT Viable': viability
})
print(f"   Done. Avg KeyGen: {avg_keygen:.4f}ms | Viability: {viability}")

# ----------------------------------------

print("\n[6/6] Benchmarking Falcon-512...")
keygen_times = []
mem_before = get_memory_kb()

for i in range(ITERATIONS):
    with oqs.Signature("Falcon-512") as sig:
        start = time.perf_counter()
        public_key = sig.generate_keypair()
        end = time.perf_counter()
        keygen_times.append((end - start) * 1000)

mem_after = get_memory_kb()
avg_keygen = sum(keygen_times) / len(keygen_times)
memory_used = mem_after - mem_before
viability = check_viability(avg_keygen, memory_used)

results.append({
    'Algorithm': 'Falcon-512',
    'Type': 'PQC Lattice',
    'Avg KeyGen (ms)': round(avg_keygen, 4),
    'Public Key (bytes)': 897,
    'Private Key (bytes)': 1281,
    'Memory (KB)': round(memory_used, 2),
    'Quantum Safe': 'YES',
    'OT Viable': viability
})
print(f"   Done. Avg KeyGen: {avg_keygen:.4f}ms | Viability: {viability}")

# ============================================
# CREATE RESULTS TABLE
# ============================================
df = pd.DataFrame(results)

print("\n")
print("="*60)
print("RESULTS TABLE")
print("="*60)
print(df.to_string(index=False))

# Save to CSV
df.to_csv('PQC_Benchmark_Results.csv', index=False)
print("\n[OK] Results saved to PQC_Benchmark_Results.csv")

# ============================================
# GENERATE GRAPHS
# All graphs saved automatically as PNG
# ============================================

algorithms = [r['Algorithm'] for r in results]
keygen_ms = [r['Avg KeyGen (ms)'] for r in results]
pub_key_sizes = [r['Public Key (bytes)'] for r in results]
priv_key_sizes = [r['Private Key (bytes)'] for r in results]
memory = [r['Memory (KB)'] for r in results]
colors = ['#e74c3c' if r['Quantum Safe'] == 'NO' 
          else '#2ecc71' for r in results]

# ----------------------------------------
# GRAPH 1: Key Generation Time
# ----------------------------------------
plt.figure(figsize=(12, 6))
bars = plt.bar(algorithms, keygen_ms, color=colors, 
               edgecolor='black', linewidth=0.5)
plt.axhline(y=OT_LATENCY_THRESHOLD_MS, 
            color='red', linestyle='--', 
            linewidth=2, label=f'OT Threshold ({OT_LATENCY_THRESHOLD_MS}ms)')
plt.title('Key Generation Time Comparison\n(Red = Classical, Green = PQC)', 
          fontsize=14, fontweight='bold')
plt.xlabel('Algorithm', fontsize=12)
plt.ylabel('Average Time (milliseconds)', fontsize=12)
plt.legend(fontsize=11)
plt.xticks(rotation=15)
for bar, val in zip(bars, keygen_ms):
    plt.text(bar.get_x() + bar.get_width()/2., 
             bar.get_height() + 0.1,
             f'{val:.3f}ms', ha='center', 
             va='bottom', fontsize=9)
plt.tight_layout()
plt.savefig('Graph1_KeyGenTime.png', dpi=300, bbox_inches='tight')
plt.close()
print("[OK] Graph 1 saved: Graph1_KeyGenTime.png")

# ----------------------------------------
# GRAPH 2: Public Key Size Comparison
# ----------------------------------------
plt.figure(figsize=(12, 6))
bars = plt.bar(algorithms, pub_key_sizes, color=colors,
               edgecolor='black', linewidth=0.5)
plt.title('Public Key Size Comparison\n(Red = Classical, Green = PQC)',
          fontsize=14, fontweight='bold')
plt.xlabel('Algorithm', fontsize=12)
plt.ylabel('Public Key Size (bytes)', fontsize=12)
plt.xticks(rotation=15)
for bar, val in zip(bars, pub_key_sizes):
    plt.text(bar.get_x() + bar.get_width()/2.,
             bar.get_height() + 5,
             f'{val}B', ha='center',
             va='bottom', fontsize=9)
plt.tight_layout()
plt.savefig('Graph2_PublicKeySize.png', dpi=300, bbox_inches='tight')
plt.close()
print("[OK] Graph 2 saved: Graph2_PublicKeySize.png")

# ----------------------------------------
# GRAPH 3: Memory Usage
# ----------------------------------------
plt.figure(figsize=(12, 6))
bars = plt.bar(algorithms, memory, color=colors,
               edgecolor='black', linewidth=0.5)
plt.axhline(y=OT_MEMORY_THRESHOLD_KB,
            color='red', linestyle='--',
            linewidth=2, 
            label=f'OT Memory Limit ({OT_MEMORY_THRESHOLD_KB}KB)')
plt.title('Memory Usage Comparison\n(Red = Classical, Green = PQC)',
          fontsize=14, fontweight='bold')
plt.xlabel('Algorithm', fontsize=12)
plt.ylabel('Memory Usage (KB)', fontsize=12)
plt.legend(fontsize=11)
plt.xticks(rotation=15)
for bar, val in zip(bars, memory):
    plt.text(bar.get_x() + bar.get_width()/2.,
             bar.get_height() + 0.5,
             f'{val}KB', ha='center',
             va='bottom', fontsize=9)
plt.tight_layout()
plt.savefig('Graph3_MemoryUsage.png', dpi=300, bbox_inches='tight')
plt.close()
print("[OK] Graph 3 saved: Graph3_MemoryUsage.png")

# ----------------------------------------
# GRAPH 4: OT Viability Summary
# ----------------------------------------
viability_counts = {'VIABLE': 0, 'BORDERLINE': 0, 'NOT VIABLE': 0}
for r in results:
    viability_counts[r['OT Viable']] += 1

plt.figure(figsize=(8, 8))
colors_pie = ['#2ecc71', '#f39c12', '#e74c3c']
plt.pie(viability_counts.values(),
        labels=viability_counts.keys(),
        colors=colors_pie,
        autopct='%1.1f%%',
        startangle=90,
        textprops={'fontsize': 13})
plt.title('OT Viability Assessment\nBased on IEC-62443 Constraints',
          fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('Graph4_OTViability.png', dpi=300, bbox_inches='tight')
plt.close()
print("[OK] Graph 4 saved: Graph4_OTViability.png")

# ----------------------------------------
# GRAPH 5: Combined Comparison
# ----------------------------------------
fig, axes = plt.subplots(1, 3, figsize=(18, 6))
fig.suptitle('PQC vs Classical Cryptography — Complete Benchmark\n'
             'For Critical Infrastructure OT Environments',
             fontsize=14, fontweight='bold')

axes[0].bar(algorithms, keygen_ms, color=colors, 
            edgecolor='black', linewidth=0.5)
axes[0].axhline(y=OT_LATENCY_THRESHOLD_MS, 
                color='red', linestyle='--', linewidth=2)
axes[0].set_title('Key Generation Time (ms)')
axes[0].set_ylabel('Milliseconds')
axes[0].tick_params(axis='x', rotation=15)

axes[1].bar(algorithms, pub_key_sizes, color=colors,
            edgecolor='black', linewidth=0.5)
axes[1].set_title('Public Key Size (bytes)')
axes[1].set_ylabel('Bytes')
axes[1].tick_params(axis='x', rotation=15)

axes[2].bar(algorithms, memory, color=colors,
            edgecolor='black', linewidth=0.5)
axes[2].axhline(y=OT_MEMORY_THRESHOLD_KB,
                color='red', linestyle='--', linewidth=2)
axes[2].set_title('Memory Usage (KB)')
axes[2].set_ylabel('Kilobytes')
axes[2].tick_params(axis='x', rotation=15)

plt.tight_layout()
plt.savefig('Graph5_Combined.png', dpi=300, bbox_inches='tight')
plt.close()
print("[OK] Graph 5 saved: Graph5_Combined.png")

# ============================================
# FINAL SUMMARY
# ============================================
print("\n")
print("="*60)
print("FINAL VIABILITY ASSESSMENT")
print("Based on IEC-62443 OT Constraints")
print(f"Latency Threshold: {OT_LATENCY_THRESHOLD_MS}ms")
print(f"Memory Threshold: {OT_MEMORY_THRESHOLD_KB}KB")
print("="*60)
for r in results:
    status = "[+]" if r['OT Viable'] == 'VIABLE' else \
             "[~]" if r['OT Viable'] == 'BORDERLINE' else "[X]"
    print(f"{status} {r['Algorithm']:15} | "
          f"KeyGen: {r['Avg KeyGen (ms)']:8.4f}ms | "
          f"Quantum Safe: {r['Quantum Safe']:3} | "
          f"OT Viable: {r['OT Viable']}")

print("\n[OK] ALL DONE!")
print("Check your PQC_Benchmark folder for:")
print("  - PQC_Benchmark_Results.csv (your data table)")
print("  - Graph1_KeyGenTime.png")
print("  - Graph2_PublicKeySize.png")
print("  - Graph3_MemoryUsage.png")
print("  - Graph4_OTViability.png")
print("  - Graph5_Combined.png")