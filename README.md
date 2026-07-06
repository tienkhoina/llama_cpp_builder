# llama-cpp-builder

## Overview

`llama-cpp-builder` là một công cụ tự động phát hiện môi trường và build `llama.cpp` trên nhiều hệ điều hành, compiler và backend khác nhau.

Mục tiêu của dự án là cung cấp **một quy trình build thống nhất**, không phụ thuộc nền tảng và không yêu cầu người dùng phải tự ghi nhớ các lệnh CMake.

Dự án **không fork**, **không sửa**, **không patch** mã nguồn của `llama.cpp`. Repository `llama.cpp` được xem là mã nguồn upstream và luôn có thể cập nhật độc lập.

---

# Design Principles

## Single Responsibility

Hệ thống được chia thành các tầng độc lập.

* Detect chỉ phát hiện môi trường.
* Planner chỉ quyết định cách build.
* Build chỉ thực thi build.
* Utilities chỉ cung cấp các hàm hỗ trợ.

Không tầng nào thực hiện công việc của tầng khác.

---

## Upstream First

* Không chỉnh sửa source của `llama.cpp`.
* Không thêm file vào `llama.cpp`.
* Không thay đổi CMake của upstream.
* Mọi output đều được sinh bên ngoài thư mục `llama.cpp`.

---

## Cross Platform

Mục tiêu hỗ trợ:

### Operating Systems

* Linux
* Windows
* macOS

### Compilers

* GCC
* Clang
* Apple Clang
* MSVC
* MinGW

### Build Generators

* Ninja
* Unix Makefiles
* Visual Studio

### Backends

* CPU
* CUDA
* Vulkan
* ROCm
* SYCL
* Metal

---

# Project Structure

```text
llama-cpp-builder/

├── llama.cpp/                  # Upstream source (do not modify)

├── build.py                    # Project entry point

├── builders/

│   ├── detect/
│   │
│   │   ├── __init__.py
│   │   ├── common.py
│   │   ├── environment.py
│   │   ├── system.py
│   │   ├── compiler.py
│   │   ├── tool.py
│   │   ├── generator.py
│   │   ├── cmake.py
│   │   └── gpu.py
│   │
│   ├── planner/
│   │
│   │   ├── backend.py
│   │   ├── compiler.py
│   │   └── generator.py
│   │
│   ├── build/
│   │
│   │   ├── configure.py
│   │   ├── compile.py
│   │   └── verify.py
│   │
│   └── utils/
│       ├── command.py
│       ├── process.py
│       ├── printer.py
│       └── logger.py
│
├── output/
│   ├── build/
│   └── logs/
│
├── requirements.txt
├── README.md
└── .gitignore
```

---

# Architecture

```text
CLI

↓

Environment Detection

↓

BuildEnvironment

↓

Planner

↓

BuildConfiguration

↓

Build Engine

↓

llama.cpp
```

Mỗi tầng chỉ có một nhiệm vụ duy nhất.

---

# Environment Detection

Thư mục:

```text
builders/detect/
```

Nhiệm vụ:

* Phát hiện môi trường.
* Không build.
* Không thay đổi hệ thống.
* Không lựa chọn compiler.
* Không lựa chọn backend.

Detect chỉ trả lời một câu hỏi:

> Máy hiện tại có những gì?

---

## Public APIs

### System

```python
detect_system() -> SystemResult
```

Thông tin:

* Operating System
* OS Version
* Architecture
* CPU
* Memory
* CPU Threads

---

### Compiler

```python
detect_compilers() -> CompilerResult
```

Thông tin:

* Available Compilers
* Default Compiler

---

### Tool

```python
detect_tools() -> ToolResult
```

Thông tin:

* Git
* Python
* CMake
* Ninja
* Make

---

### Generator

```python
detect_generators() -> GeneratorResult
```

Thông tin:

* Ninja
* Unix Makefiles
* Visual Studio

---

### CMake

```python
detect_cmake() -> CMakeResult
```

Thông tin:

* Version
* Path

---

### GPU

```python
detect_gpu() -> GPUResult
```

Thông tin:

* NVIDIA
* AMD
* Intel
* Apple GPU

Đồng thời phát hiện:

* CUDA
* ROCm
* Vulkan
* SYCL
* Metal

---

### Environment

```python
detect_environment() -> BuildEnvironment
```

Đây là API tổng hợp.

API này gọi toàn bộ detector và tạo đối tượng `BuildEnvironment`.

Không module nào khác được gọi detector trực tiếp.

---

# Planner

Thư mục:

```text
builders/planner/
```

Planner không phát hiện môi trường.

Planner chỉ quyết định cách build.

Input:

```text
BuildEnvironment
```

Output:

```text
BuildConfiguration
```

---

## Public APIs

### Compiler

```python
select_compiler(environment)
```

---

### Generator

```python
select_generator(environment)
```

---

### Backend

```python
select_backend(environment)
```

---

# Build Engine

Thư mục:

```text
builders/build/
```

Build Engine không detect.

Build Engine không quyết định backend.

Build Engine chỉ thực hiện build.

---

## Public APIs

### Configure

```python
configure(configuration)
```

Sinh lệnh CMake.

Ví dụ:

```text
cmake -S llama.cpp ...
```

---

### Compile

```python
compile(configuration)
```

Thực hiện:

```text
cmake --build ...
```

---

### Verify

```python
verify(configuration)
```

Kiểm tra:

* llama-cli
* llama-server
* Các binary yêu cầu

---

# Core Data Structures

## BuildEnvironment

Đây là đối tượng trung tâm của toàn bộ hệ thống.

```text
BuildEnvironment

├── system
├── compilers
├── tools
├── generators
├── cmake
└── gpu
```

Không truyền từng biến riêng lẻ giữa các module.

Mọi planner đều chỉ nhận `BuildEnvironment`.

---

## BuildConfiguration

Được sinh bởi Planner.

```text
BuildConfiguration

├── compiler
├── generator
├── backend
├── build_type
├── source_dir
└── build_dir
```

Build Engine chỉ làm việc với `BuildConfiguration`.

---

# Execution Flow

```text
build.py

↓

detect_environment()

↓

BuildEnvironment

↓

select_compiler()

↓

select_generator()

↓

select_backend()

↓

BuildConfiguration

↓

configure()

↓

compile()

↓

verify()

↓

Success
```

---

# Rules

## Detect Layer

* Không build.
* Không sửa hệ thống.
* Không lựa chọn backend.
* Không lựa chọn compiler.

---

## Planner Layer

* Không detect.
* Không build.

---

## Build Layer

* Không detect.
* Không quyết định compiler.
* Không quyết định backend.

---

## Utilities

Utilities không chứa business logic.

Chỉ cung cấp:

* subprocess wrapper
* logging
* printing
* command execution

---

# Output

Mọi output được sinh trong:

```text
output/

├── build/
└── logs/
```

Không ghi file vào `llama.cpp`.

---

# Long-term Goal

Sau khi hoàn thiện, `build.py` chỉ còn vai trò điều phối:

```python
environment = detect_environment()

configuration = create_build_configuration(environment)

configure(configuration)

compile(configuration)

verify(configuration)
```

Toàn bộ logic sẽ nằm trong các module chuyên trách, giúp hệ thống dễ mở rộng, dễ kiểm thử và dễ bảo trì.
