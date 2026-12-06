# syntax=docker/dockerfile:1
FROM pytorch/pytorch:2.13.0-cuda13.0-cudnn9-runtime@sha256:db80a41f8428644cebcb3d75b0b62df334ab6c0e75785951eb25f48bfbd42407 AS native-preview

ENV PIP_DISABLE_PIP_VERSION_CHECK=1 \
    HF_HUB_DISABLE_TELEMETRY=1 \
    HF_HUB_OFFLINE=1 \
    TRANSFORMERS_OFFLINE=1 \
    XDG_CACHE_HOME=/data/cache \
    HF_HOME=/data/cache/huggingface \
    TORCH_HOME=/data/cache/torch \
    TORCHINDUCTOR_CACHE_DIR=/data/cache/torchinductor

RUN apt-get update \
    && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 python3-venv \
    && rm -rf /var/lib/apt/lists/*

# Pin the same native Direct3D-V3 revision as the preview container.
ARG COMFYUI_VERSION=0.47.0
ARG COMFYUI_REF=59789a7f786c4dcee4926556472810861aee3c90
ARG COMFYUI_SHA256=7f2453e65242c7cab3bdecaa16dff5dda89754a7b408a4480d6e1382c8fcc6fc
ADD --checksum=sha256:${COMFYUI_SHA256} https://github.com/Comfy-Org/ComfyUI/archive/${COMFYUI_REF}.tar.gz /tmp/comfyui.tar.gz
RUN mkdir /opt/comfyui \
    && tar -xzf /tmp/comfyui.tar.gz --strip-components=1 -C /opt/comfyui \
    && python -m venv --system-site-packages /opt/comfyui-venv \
    && /opt/comfyui-venv/bin/python -c "import torch; assert torch.__version__.split('+')[0] == '2.13.0'; print(torch.__version__, torch.version.cuda)" \
    && /opt/comfyui-venv/bin/python -m pip install --no-cache-dir 'torch==2.13.0' -r /opt/comfyui/requirements.txt \
    && rm /tmp/comfyui.tar.gz

ENV PATH="/opt/comfyui-venv/bin:${PATH}" \
    CUDA_CACHE_PATH=/data/cache/nvidia \
    TRITON_CACHE_DIR=/data/cache/triton

WORKDIR /opt/comfyui
USER 1000:1000
ENTRYPOINT ["/opt/comfyui-venv/bin/python", "/opt/comfyui/main.py"]
CMD ["--base-directory", "/data", "--listen", "0.0.0.0", "--port", "8188", "--cuda-device", "0", "--reserve-vram", "1.0", "--offline", "--disable-all-custom-nodes"]

FROM native-preview AS ultratex

USER root
RUN apt-get update \
    && apt-get install -y --no-install-recommends gcc libegl1 libegl-mesa0 libgl1-mesa-dri \
    && rm -rf /var/lib/apt/lists/*

ADD --checksum=sha256:6b1fbb81abfaa6099fff19a1d0bbfff688c6ee29a62065ff3b294c163e7b7bb5 https://codeload.github.com/Mstafa-awad/UltraTex-ComfyUI-nodes/tar.gz/4dea3ff0c61e0ec0aa82808ffe2299f14089db92 /tmp/ultratex.tar.gz
ADD --checksum=sha256:1b581293d3aeff3de2dcd9de794711f1b6ee953b12a12e066a5daac5d51aa4be https://codeload.github.com/city96/ComfyUI-GGUF/tar.gz/4dfc025e4be06ba9c210bd1189546f7af67f445d /tmp/gguf.tar.gz

COPY enable-egl.py /tmp/enable-egl.py
RUN mkdir -p /opt/ultratex-nodes/comfyui_ultratex_modular /opt/ultratex-nodes/ComfyUI-GGUF \
    && tar -xzf /tmp/ultratex.tar.gz --strip-components=1 -C /opt/ultratex-nodes/comfyui_ultratex_modular \
    && tar -xzf /tmp/gguf.tar.gz --strip-components=1 -C /opt/ultratex-nodes/ComfyUI-GGUF \
    && /opt/comfyui-venv/bin/python /tmp/enable-egl.py /opt/ultratex-nodes/comfyui_ultratex_modular/core/render.py \
    && /opt/comfyui-venv/bin/python -m pip install --no-cache-dir \
       'gguf==0.17.1' 'moderngl==5.12.0' 'glcontext==3.0.0' 'trimesh==4.9.0' 'threadpoolctl==3.6.0' \
    && /opt/comfyui-venv/bin/python -c 'import gguf, moderngl, triton, trimesh, threadpoolctl, psutil' \
    && rm /tmp/ultratex.tar.gz /tmp/gguf.tar.gz /tmp/enable-egl.py

COPY extra_model_paths.yaml /opt/ultratex-extra-model-paths.yaml
USER 1000:1000

FROM ultratex AS vecshape

USER root
ADD --checksum=sha256:f346f716e702c0cd431e46195782b5a7a7f153aea1fd8eff30abf1efe83d5cea https://codeload.github.com/Mstafa-awad/VecShape-ComfyUI-nodes/tar.gz/3afe2c5b9dfb72bb77a5b35ee727d23457c8b9a8 /tmp/vecshape.tar.gz
RUN mkdir -p /opt/ultratex-nodes/VecShape-ComfyUI-nodes \
    && tar -xzf /tmp/vecshape.tar.gz --strip-components=1 -C /opt/ultratex-nodes/VecShape-ComfyUI-nodes \
    && /opt/comfyui-venv/bin/python -m pip install --no-cache-dir 'scikit-image==0.25.2' \
    && /opt/comfyui-venv/bin/python -c 'import skimage, torch, torchvision, transformers, huggingface_hub' \
    && rm /tmp/vecshape.tar.gz

USER 1000:1000

FROM vecshape AS skintoken

USER root
ADD --checksum=sha256:ae02f00c2bf77bd4bebbf2cae567a342f1e278f2196502f2af1ffbfb90c3a550 https://codeload.github.com/Rizzlord/ComfyUI-SkinToken/tar.gz/4a83157322d222b2e8e0f05acc9dff0daae567ce /tmp/skintoken.tar.gz
RUN apt-get update \
    && apt-get install -y --no-install-recommends libice6 libsm6 libx11-6 libxext6 libxfixes3 libxi6 libxkbcommon0 libxrender1 xz-utils \
    && rm -rf /var/lib/apt/lists/* \
    && mkdir -p /opt/ultratex-nodes/ComfyUI-SkinToken /opt/blender \
    && tar -xzf /tmp/skintoken.tar.gz --strip-components=1 -C /opt/ultratex-nodes/ComfyUI-SkinToken \
    && /opt/comfyui-venv/bin/python -m pip install --no-cache-dir 'torch==2.13.0' 'numpy>=2,<3' 'trimesh==4.9.0' 'diffusers==0.37.1' \
        -r /opt/ultratex-nodes/ComfyUI-SkinToken/requirements.txt \
    && rm /tmp/skintoken.tar.gz

RUN --mount=type=bind,from=skintoken_blender,source=blender-5.3.0-linux-x64.tar.xz,target=/tmp/blender.tar.xz \
    printf '%s  %s\n' dacb8264197a3f7fda6001285a5a506fc97ee943881261c2c3bd63c882f22e05 /tmp/blender.tar.xz | sha256sum --check \
    && tar -xJf /tmp/blender.tar.xz --strip-components=1 -C /opt/blender \
    && /opt/blender/blender --background --factory-startup --version

COPY skintoken_io /opt/ultratex-nodes/local_ai_skintoken_io
ENV SKINTOKEN_BLENDER_BIN=/opt/blender/blender \
    SKINTOKEN_FORCE_HEADLESS=1
USER 1000:1000
