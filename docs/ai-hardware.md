# AI box hardware and calibration baseline

Verified locally on 2026-10-30 using `lscpu`, `free`, `nvidia-smi`, sysfs DMI,
`lsblk` and `findmnt`. This record contains hardware relevant to inference;
it excludes serial numbers, machine identifiers and package inventories.

| Component | Verified configuration |
| --- | --- |
| CPU | AMD Ryzen 7 5800X, 8 physical cores / 16 threads, one NUMA node; AVX2, no AVX-512 |
| Motherboard | ASUS ROG STRIX X570-E GAMING, Rev X.0x |
| System RAM | 128 GB nominal; Linux exposes about 125.7 GiB usable |
| GPUs | 2 × NVIDIA GeForce RTX 3090, 24576 MiB each; 48 GiB aggregate GPU memory |
| GPU power limit | 350 W per GPU |
| GPU links | Each reports x8 negotiated width and Gen4 capability; GPU-to-GPU topology is PHB, through the PCIe host bridge, with no NVLink link reported |
| NVIDIA driver | 610.57.04 |
| Storage | 2 × Samsung SSD 970 EVO Plus 2TB NVMe SSD |
| Model storage | ComfyUI weights under `~/.local/share/comfyui/models` are on the encrypted system SSD mounted at `/home`. The separate data SSD mounts at `/mnt/data` and holds selected Strata assets. |
| Kernel at verification | 7.2.5-3-omarchy |

PCIe generation drops to Gen1 when idle; verify negotiated generation while
inference is active before treating an idle reading as a bandwidth limitation.
RAM module count, configured memory speed/timings and BIOS settings have not
been verified. Aggregate GPU memory is distributed across the two cards;
individual allocations must fit the selected engine's placement.

## Strata 0.2.8 tuning baseline

The selected Qwen model is `qwen3.8-flash-next-iq3-s-028` with Control/engine
0.1.54. Its 256K profile uses both GPUs, MTP4, INT8 KV, GPU vision and a
26.82 GiB PLE table locked in system RAM. Retained tuning includes PCIe share
0.35, draft confidence 0.70, automatic CPU workers (observed 7), disabled
conversation caching and a 1136 MiB second-GPU reserve.

The separate DeepSeek profile `deepseek-v4.1-flash-iq2-xs-028` uses 256K,
IQ2_XS, both GPUs, TP1 and a 112 GB expert-store limit. DSpark is automatic
and was not loaded during validation. These are separate engine families;
Qwen tuning flags must not be assumed to apply to DeepSeek.

Qwen's inherited calibration was measured on engine 0.1.48 on this hardware.
It found a 3.1% short-prompt generation improvement, near the tool's 3% threshold.
A quick automatic tune on Qwen engine 0.1.54 confirmed the current profile
within the tested search space; DeepSeek has not been tuned on 0.1.54.
Full-context memory safety and sustained performance remain unverified.

A new calibration should compare current tuning against the new engine defaults,
use repeated paired measurements, cover prompt processing and generation,
retain GPU vision's memory footprint for Qwen, and monitor RAM, swap and VRAM.
Keep context and quantization fixed when comparing speed. Use representative
coding/chat requests and a longer-context memory check before accepting gains.
Run one engine at a time with other GPU jobs and model downloads idle; restore
normal llama-swap ownership afterward.

The bundled `strata tune auto --help` describes a quick run as about 20 minutes;
actual time depends on model loading and the search. DeepSeek's read-only
`tune plan` reports `engine_flags_known: false` with a generic search space, so
its supported knobs require verification before a sweep. Qwen quick tuning
completed in 568.2 seconds across seven engine runs, using the coding workload
and report-only mode. No preset was saved or live settings changed.
[Measured tuning results](../system/local-ai/strata-0.2.8.md#automatic-qwen-tuning).

[Strata 0.2.8 profiles, restore procedure and validation](../system/local-ai/strata-0.2.8.md).
