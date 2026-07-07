# RUN.md

This document contains the most common commands for running and testing the llama.cpp Builder.

---

# Default Build

Automatically detect the best compiler, generator and backend.

```bash
python build.py \
    --source ./llama.cpp \
    --build-dir ./output
```

Clean build:

```bash
rm -rf output

python build.py \
    --source ./llama.cpp \
    --build-dir ./output
```

---

# Compiler

## GCC

```bash
python build.py \
    --source ./llama.cpp \
    --build-dir ./output \
    --compiler gcc
```

## Clang

```bash
python build.py \
    --source ./llama.cpp \
    --build-dir ./output \
    --compiler clang
```

## MSVC (Windows)

```bash
python build.py \
    --source ./llama.cpp \
    --build-dir ./output \
    --compiler msvc
```

---

# Generator

## Ninja

```bash
python build.py \
    --source ./llama.cpp \
    --build-dir ./output \
    --generator ninja
```

## Unix Makefiles

```bash
python build.py \
    --source ./llama.cpp \
    --build-dir ./output \
    --generator "unix makefiles"
```

## Visual Studio (Windows)

```bash
python build.py \
    --source ./llama.cpp \
    --build-dir ./output \
    --generator "visual studio"
```

---

# Backend

## CPU

```bash
python build.py \
    --source ./llama.cpp \
    --build-dir ./output \
    --backend cpu
```

## CUDA

```bash
python build.py \
    --source ./llama.cpp \
    --build-dir ./output \
    --backend cuda
```

## HIP

```bash
python build.py \
    --source ./llama.cpp \
    --build-dir ./output \
    --backend hip
```

## SYCL

```bash
python build.py \
    --source ./llama.cpp \
    --build-dir ./output \
    --backend sycl
```

## Vulkan

```bash
python build.py \
    --source ./llama.cpp \
    --build-dir ./output \
    --backend vulkan
```

## OpenCL

```bash
python build.py \
    --source ./llama.cpp \
    --build-dir ./output \
    --backend opencl
```

## Metal (macOS)

```bash
python build.py \
    --source ./llama.cpp \
    --build-dir ./output \
    --backend metal
```

---

# Combined Examples

## GCC + Ninja + CUDA

```bash
python build.py \
    --source ./llama.cpp \
    --build-dir ./output \
    --compiler gcc \
    --generator ninja \
    --backend cuda
```

## GCC + Make + CUDA

```bash
python build.py \
    --source ./llama.cpp \
    --build-dir ./output \
    --compiler gcc \
    --generator "unix makefiles" \
    --backend cuda
```

## Clang + Ninja + CPU

```bash
python build.py \
    --source ./llama.cpp \
    --build-dir ./output \
    --compiler clang \
    --generator ninja \
    --backend cpu
```

---

# Build Type

## Release

```bash
python build.py \
    --source ./llama.cpp \
    --build-dir ./output \
    --build-type Release
```

## Debug

```bash
python build.py \
    --source ./llama.cpp \
    --build-dir ./output \
    --build-type Debug
```

## RelWithDebInfo

```bash
python build.py \
    --source ./llama.cpp \
    --build-dir ./output \
    --build-type RelWithDebInfo
```

## MinSizeRel

```bash
python build.py \
    --source ./llama.cpp \
    --build-dir ./output \
    --build-type MinSizeRel
```

---

# Parallel Build

```bash
python build.py \
    --source ./llama.cpp \
    --build-dir ./output \
    -j 16
```

---

# Clean Build

```bash
python build.py \
    --source ./llama.cpp \
    --build-dir ./output \
    --clean
```

---

# Verbose

```bash
python build.py \
    --source ./llama.cpp \
    --build-dir ./output \
    --verbose
```

---

# CMake Generators

List all generators available on the current machine.

```bash
cmake --help
```

---

# Expected Output

```
============================================================
llama.cpp Builder
============================================================

[INFO] Detecting build environment...
[ OK ] Environment detected.

[INFO] Planning build...
[ OK ] Build plan created.

[INFO] Compiler
  GCC

[INFO] Generator
  Ninja

[INFO] Backend
  CUDA

[INFO] Configure command
...

[INFO] Build command
...

[INFO] Building...

Building:  52%|██████████████▋           | 352/672
```

Progress bars are shown automatically when the underlying build system supports incremental progress output (e.g. Ninja).