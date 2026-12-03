import subprocess
import time
import matplotlib.pyplot as plt

# Configuration
CORES = 4
DURATION = 1200  # 20 minutes in seconds
OUTPUT_IMAGE = "thermal_test_results.png"
LOAD_PERCENT = 66.66

def get_cpu_temp():
    with open("/sys/class/thermal/thermal_zone0/temp", "r") as f:
        return float(f.read().strip()) / 1000.0

timestamps = []
temperatures = []

print(f"Running {CORES}-core stress test for {DURATION // 60} minutes...")

stress_proc = subprocess.Popen(
    [
	"stress-ng",
	"--cpu", str(CORES),
	"--cpu-load", str(LOAD_PERCENT),
	"--timeout", f"{DURATION}s"
    ],
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL
)

start_time = time.time()
elapsed =0

try:
    while stress_proc.poll() is None and elapsed < DURATION:
        elapsed = time.time() - start_time
        temp = get_cpu_temp()

        timestamps.append(elapsed / 60.0)  # Store time in minutes
        temperatures.append(temp)

        print(f"\rElapsed: {elapsed/60:5.1f} / {DURATION//60} min | Current Temp: {temp:.1f}°C", end="", flush=True)
        time.sleep(1)
finally:
    stress_proc.terminate()

print("\nGenerating plot...")

plt.figure(figsize=(10, 5))
plt.plot(timestamps, temperatures, color="#d62728", linewidth=1.8, label="CPU Temp")
plt.axhline(y=80, color="orange", linestyle="--", label="Soft Throttle (80°C)")
plt.axhline(y=85, color="black", linestyle=":", label="Hard Throttle (85°C)")

plt.title(f"Raspberry Pi 4B 66% CPU Load Temperature Test - 20 Min)")
plt.xlabel("Time (minutes)")
plt.ylabel("Temperature (°C)")
plt.grid(True, linestyle="--", alpha=0.6)
plt.legend()
plt.tight_layout()

plt.savefig(OUTPUT_IMAGE, dpi=150)
print(f"Done! Plot saved to {OUTPUT_IMAGE}")
