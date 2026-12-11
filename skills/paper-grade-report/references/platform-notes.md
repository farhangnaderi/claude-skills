# Measurement notes by platform

## NVIDIA Jetson (Orin Nano / NX / AGX)

- Power mode: `nvpmodel -q`; modes listed in `/etc/nvpmodel.conf`. Some mode changes need a reboot
  (`NVPM WARN: Reboot required`) - check `nvpmodel -q` after switching and never trust a run labelled with a mode
  that did not apply. Changing modes or rebooting is the user's call.
- Clocks: `sudo jetson_clocks --store <file>` before, `sudo jetson_clocks` to pin, `--restore <file>` after.
  Pinned clocks change idle power for the whole mission; measure both and report the energy trade-off.
- GPU clock now: `/sys/class/devfreq/17000000.gpu/cur_freq` (path differs per module; `ls /sys/class/devfreq`).
- Averaged telemetry: `tegrastats --interval 100` gives VDD_IN (board input), VDD_CPU_GPU_CV, VDD_SOC, RAM,
  SWAP, GR3D_FREQ (GPU busy %), junction temperature.
- High-rate board power: INA3221 via sysfs, e.g. `/sys/bus/i2c/drivers/ina3221/1-0040/hwmon/hwmon*/in1_input`
  (mV) and `curr1_input` (mA); check `in*_label` for which channel is VDD_IN. Poll in a *separate process*
  (seek(0)+read every 2 ms, write binary records) so the GIL does not perturb the measured code. The sensor only
  updates about every 30 ms on Orin Nano: report that resolution.
- Unified memory: GPU allocations come out of the same RAM; report process RSS, torch allocated/reserved and
  system RAM in use together. The CUDA context alone is ~100+ MB RSS.
- PyTorch on aarch64 from PyPI includes CUDA for recent versions; install into a venv, not system Python.

## PyTorch timing

- `torch.cuda.synchronize()` before reading the clock; warm up (first kernels, allocator, graph capture) before
  measuring; report median, p95 and max over >= 30 repetitions.
- Small networks are launch-overhead bound: time per step is flat in batch size. CUDA graphs (static input
  buffers, static index tensor, capture fwd+bwd+clip+optimizer step) remove it; restore weights and zero the
  optimizer state after the capture warm-up steps.

## ROS 2 transport tests

- Isolate from any vehicle/robot network: `ROS_DOMAIN_ID=<unused>`, `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST`.
- Force the network path on one machine: `FASTDDS_BUILTIN_TRANSPORTS=UDPv4` (otherwise shared memory is used
  and latency is unrealistically low). Say "loopback" in the paper.
- Measure: periodic small messages (sequence number + send time in the payload -> loss, gaps, latency
  median/p99/max), one large payload (transfer time, integrity hash), and a late-joining subscriber with
  transient-local QoS (time from subscribe to receipt is dominated by discovery).
- `source /opt/ros/<distro>/setup.bash` fails under `set -u`; wrap it in `set +u ... set -u`.

## Raspberry Pi / other CPUs

- Run the same NumPy/runtime script on the real device; numbers from another CPU are a proxy only.
- `taskset` and `chrt` matter for control loops; report the governor (`cpufreq`) used.
