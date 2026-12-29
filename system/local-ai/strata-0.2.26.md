# Qwen4 35B-A3B on Strata 0.2.26 rollback runtime

The active profiles use [Strata 0.2.45](strata-qwen4-q4-xl.md). The retained
0.2.26 profile for `qwen4-35b-a3b-q4-xl-strata-0226` uses the CUDA 13 Qwen4 engine
0.1.74, the Unsloth Q4 XL checkpoint, both RTX 3090s, a 524,288-token context
and INT8 KV cache. The MTP draft layer uses two speculative tokens when the
engine enables it. The BF16 image projector runs on the CPU. The LAN UI and
Monitor tab use
`http://192.168.0.181:8000/upstream/qwen4-35b-a3b-q4-xl-strata-0226/`.
The backend binds to loopback port 5870 and joins the exclusive GPU group
and the suspend guard.

The Parallel 2 and Parallel 4 profiles reuse the same checkpoint, vision
projector, and MTP weights. Each slot has a 524,288-token context with INT8 KV.
Both profiles enable Strata's pipelined concurrency and use the exclusive GPU
group and suspend guard.

| llama-swap selector ID | Slots | Backend port |
|---|---:|---:|
| `qwen4-35b-a3b-q4-xl-strata-0226-p2` | 2 | 5873 |
| `qwen4-35b-a3b-q4-xl-strata-0226-p4` | 4 | 5874 |

Both profiles expose the web UI and Monitor at
`http://192.168.0.181:8000/upstream/<selector-id>/`.

## Restore

Restore the two Strata packages in [the release manifest](strata-0.2.26.json)
with the SHA-256 verification and extraction procedure in the
[Strata 0.2.24 instructions](strata-0.2.24.md#restore), using the 0.2.26 manifest
and a separate archive cache. The 0.2.26 stable feed was verified with
signing key `5d1bc23abbeffd0d`, sequence 142.

Obtain the two Q4 XL GGUF shards and the BF16 projector from
[Unsloth revision 85a51187](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/tree/85a51187d937d87d799be9a10fa30732ee31432c).

```bash
gguf_dir=/mnt/data/models/qwen4-35b-a3b/gguf
work=/mnt/data/models/qwen4-35b-a3b/strata-0.2.26-q4-xl
terminal="$HOME/.local/share/strata-0.2.26/terminal"
source_url=https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/resolve/85a51187d937d87d799be9a10fa30732ee31432c
mkdir -p "$gguf_dir" "$work" "$HOME/.local/share/strata-0.2.26/runtime"
for part in 00001 00002; do
  shard="Qwen4-35B-A3B-UD-Q4_K_XL-$part-of-00002.gguf"
  if [ ! -f "$gguf_dir/$shard" ]; then
    curl -fL -C - -o "$gguf_dir/$shard.partial" "$source_url/UD-Q4_K_XL/$shard"
    mv "$gguf_dir/$shard.partial" "$gguf_dir/$shard"
  fi
done
if [ ! -f "$gguf_dir/mmproj-BF16.gguf" ]; then
  curl -fL -C - -o "$gguf_dir/mmproj-BF16.gguf.partial" "$source_url/mmproj-BF16.gguf"
  mv "$gguf_dir/mmproj-BF16.gguf.partial" "$gguf_dir/mmproj-BF16.gguf"
fi
(cd "$gguf_dir" && sha256sum --check <<'CHECKSUMS'
c70ce391c1a6bb464837e52c5c5648292cb48b7ab38fb01b2238ed0676b97cb8  Qwen4-35B-A3B-UD-Q4_K_XL-00001-of-00002.gguf
419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4  Qwen4-35B-A3B-UD-Q4_K_XL-00002-of-00002.gguf
db3ccef727493272bd338ca87a3e186caaf5fe442118de1c561f7e07ac15a70e  mmproj-BF16.gguf
CHECKSUMS
)
for shard in "$gguf_dir"/Qwen4-35B-A3B-UD-Q4_K_XL-*.gguf; do
  if [ ! -e "$work/${shard##*/}" ]; then ln "$shard" "$work/"; fi
done
(
  cd "$terminal"
  ./python/bin/python3 - "$work" <<'PY'
from pathlib import Path
import sys
import setup
from strata_control import qwen4_family

work = Path(sys.argv[1])
shard = work / "Qwen4-35B-A3B-UD-Q4_K_XL-00001-of-00002.gguf"
setup.qwen4_gguf_prepare(work, shard, work / "pack")
qwen4_family.write_uniform_profile(work / qwen4_family.GGUF_PROFILE_FILE)
setup.qwen4_gguf_mtp_rt(work)
PY
)
```

Apply the captured profiles with Chezmoi. To switch back, point the three
existing selectors' runtime paths and display versions to 0.2.26 in the
llama-swap configuration, validate it, and reload llama-swap.

## 0.2.26 baseline verification

The Q4 XL shards and release archives passed checksum verification. The live
engine reported both GPUs, all 10,240 expert slots in VRAM, INT8 KV with
32,768 tokens per QSA layer held in VRAM, and a 524,288-token context limit.
The backend uses Strata's canonical GGUF model name and llama-swap maps the
public selector ID to it.

Streaming arithmetic and image identification passed through llama-swap. The
LAN route returned the UI, all 17 static dependencies, and monitor metrics
with a browser Origin header. One request with 9,972 prompt tokens and
240 generated tokens reported 5,543 prompt tokens/s and 215 decode tokens/s.
MTP accepted 99 of 120 draft tokens during that request. A prompt near the
configured context limit remains untested.

Both parallel profiles reported their configured slot counts, active MTP, and
all 10,240 expert slots in VRAM. A timed burst of 480 output tokens per request
reached 263 tokens/s combined on Parallel 2 and 380 tokens/s on Parallel 4.
Monitor metrics showed every slot decoding concurrently. Each profile passed
image identification and served its LAN UI, all 17 static assets, and monitor
metrics with a browser Origin header. The suspend guard detected traffic on
both backend ports. Concurrent requests near the context limit remain untested.
