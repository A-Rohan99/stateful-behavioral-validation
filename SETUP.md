# SETUP.md — one-time setup per laptop

All commands run in WSL Ubuntu, from the repository root.

## 1. Tools

```bash
sudo apt update && sudo apt install -y build-essential cmake git shellcheck curl
curl -LsSf https://astral.sh/uv/install.sh | sh
exec "$SHELL"
uv sync && uv run pytest
```

## 2. CPU engine

```bash
scripts/build_at_commit.sh v1.1.1 cpu
```

With 12 GB of RAM or less, run it as `SBV_JOBS=2 scripts/build_at_commit.sh v1.1.1 cpu`.

## 3. CUDA engine

Never install a Linux NVIDIA driver in WSL; the Windows driver provides it.

```bash
nvidia-smi
nvcc --version
gcc --version
```

If `nvcc` is missing, open https://developer.nvidia.com/cuda-downloads and select Linux,
x86_64, **WSL-Ubuntu**, 2.0, deb (network). Run the commands it shows for the toolkit. The
WSL-Ubuntu option is the one that leaves out the Linux driver.

Each CUDA release supports host compilers only up to a certain GCC version. If the build
reports an unsupported GNU version, install an older compiler and pass it through
`SBV_CMAKE_ARGS="-DCMAKE_CUDA_HOST_COMPILER=/usr/bin/g++-<version>"`.

## 4. Vulkan engine

```bash
sudo apt install -y libvulkan-dev glslc vulkan-tools spirv-headers
vulkaninfo --summary
```

`deviceName` must be the NVIDIA GPU. If it is `llvmpipe`, Vulkan is running on the CPU;
record that and do not report GPU results from it.
