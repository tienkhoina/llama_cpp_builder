# DESIGN.md

## Đặc tả thiết kế hệ thống `llama-cpp-builder`

---

# Chương 1. Giới thiệu

## 1.1. Mục đích tài liệu

Tài liệu này là **đặc tả thiết kế (Software Design Specification)** của dự án **llama-cpp-builder**.

Mục đích của tài liệu là mô tả đầy đủ kiến trúc, các thành phần, luồng xử lý, mô hình dữ liệu và các quy tắc phát triển của hệ thống trước khi triển khai mã nguồn. Tài liệu đóng vai trò là nguồn tham chiếu chính (Single Source of Truth) cho toàn bộ dự án.

Đối tượng sử dụng:

* Nhà phát triển tham gia xây dựng dự án.
* Người bảo trì dự án.
* Các hệ thống AI/LLM được sử dụng để sinh hoặc chỉnh sửa mã nguồn.
* Người thực hiện kiểm thử hoặc đánh giá kiến trúc.

Mọi thay đổi về kiến trúc phải được cập nhật trong tài liệu này trước khi thay đổi mã nguồn.

---

## 1.2. Mục tiêu của dự án

`llama-cpp-builder` là công cụ tự động phát hiện môi trường và build `llama.cpp` trên nhiều nền tảng khác nhau thông qua CMake.

Các mục tiêu chính:

* Tự động phát hiện môi trường build.
* Hỗ trợ Linux, Windows và macOS.
* Hỗ trợ nhiều compiler (GCC, Clang, Apple Clang, MSVC, MinGW).
* Hỗ trợ nhiều backend (CPU, CUDA, Vulkan, ROCm, SYCL, Metal).
* Tự động lựa chọn cấu hình build phù hợp hoặc cho phép người dùng chỉ định.
* Chuẩn hóa toàn bộ quy trình build trên mọi nền tảng.
* Dễ dàng mở rộng khi `llama.cpp` bổ sung compiler hoặc backend mới.
* Không phụ thuộc vào các script build riêng của từng hệ điều hành.

---

## 1.3. Phạm vi

### Bao gồm

Dự án chịu trách nhiệm:

* Phát hiện thông tin hệ thống.
* Phát hiện compiler, generator, CMake và các công cụ cần thiết.
* Phát hiện GPU và các backend hỗ trợ.
* Lựa chọn cấu hình build.
* Sinh lệnh CMake.
* Thực hiện configure và compile.
* Kiểm tra kết quả build.
* Ghi log toàn bộ quá trình build.
* Sinh thông báo lỗi và hướng dẫn khắc phục khi môi trường chưa đáp ứng yêu cầu.

### Không bao gồm

Dự án **không** chịu trách nhiệm:

* Chỉnh sửa mã nguồn của `llama.cpp`.
* Patch hoặc thay đổi CMake của upstream.
* Huấn luyện mô hình AI.
* Chạy hoặc benchmark mô hình.
* Quản lý model GGUF.
* Tải model từ Internet.
* Quản lý package của hệ điều hành.
* Cài đặt tự động compiler hoặc driver GPU.
* Thay đổi cấu hình hệ điều hành của người dùng.

Mọi chức năng nằm ngoài phạm vi trên sẽ không được triển khai trong dự án này.

---

## 1.4. Thuật ngữ

| Thuật ngữ               | Ý nghĩa                                                                                 |
| ----------------------- | --------------------------------------------------------------------------------------- |
| **Builder**             | Thành phần thực hiện quá trình configure, compile và verify.                            |
| **Detector**            | Thành phần phát hiện thông tin môi trường, không thực hiện build.                       |
| **Planner**             | Thành phần quyết định cấu hình build dựa trên kết quả detect.                           |
| **Build Environment**   | Toàn bộ thông tin môi trường được phát hiện trước khi build.                            |
| **Build Configuration** | Cấu hình build do Planner sinh ra và được Builder sử dụng.                              |
| **Backend**             | Cơ chế tăng tốc được sử dụng bởi `llama.cpp` (CPU, CUDA, Vulkan, ROCm, SYCL, Metal...). |
| **Compiler**            | Trình biên dịch C/C++ được sử dụng để build.                                            |
| **Generator**           | Build generator của CMake (Ninja, Unix Makefiles, Visual Studio...).                    |
| **Configure**           | Bước sinh hệ thống build bằng CMake.                                                    |
| **Compile**             | Bước biên dịch mã nguồn thành các tệp thực thi.                                         |
| **Verify**              | Bước kiểm tra các tệp thực thi được sinh ra sau khi build.                              |
| **Upstream**            | Repository `llama.cpp` gốc được dự án sử dụng làm nguồn build.                          |

### Quy ước

Trong toàn bộ tài liệu:

* "Detect" luôn chỉ quá trình phát hiện môi trường.
* "Planner" luôn chỉ quá trình lựa chọn cấu hình build.
* "Builder" luôn chỉ quá trình thực hiện build.
* `llama.cpp` luôn được xem là dự án upstream và không bị chỉnh sửa bởi `llama-cpp-builder`.


# Chương 2. Triết lý thiết kế

Chương này mô tả các nguyên tắc thiết kế cốt lõi của dự án. Đây là các nguyên tắc bất biến và là cơ sở cho mọi quyết định về kiến trúc, triển khai và mở rộng hệ thống.

---

## 2.1. Nguyên tắc trách nhiệm đơn nhất (Single Responsibility)

Mỗi module, lớp hoặc hàm chỉ được chịu trách nhiệm cho **một mục đích duy nhất**.

Ví dụ:

* Detector chỉ phát hiện môi trường.
* Planner chỉ quyết định cấu hình build.
* Builder chỉ thực hiện quá trình build.
* Verify chỉ kiểm tra kết quả build.

Một thành phần không được đồng thời thực hiện nhiều vai trò khác nhau.

Việc phân tách trách nhiệm giúp:

* Dễ kiểm thử.
* Dễ bảo trì.
* Dễ mở rộng.
* Giảm ảnh hưởng dây chuyền khi thay đổi.

---

## 2.2. Phân tách trách nhiệm (Separation of Concerns)

Toàn bộ hệ thống được chia thành các tầng độc lập.

Mỗi tầng chỉ biết những thông tin cần thiết để thực hiện nhiệm vụ của mình.

Các tầng không được thực hiện công việc của tầng khác.

Luồng xử lý của hệ thống luôn tuân theo thứ tự:

```text
Detect

↓

Planner

↓

Build

↓

Verify
```

Không được phép bỏ qua hoặc đảo ngược thứ tự trên.

---

## 2.3. Tôn trọng upstream

Repository `llama.cpp` luôn được xem là mã nguồn upstream.

Dự án không được:

* Chỉnh sửa mã nguồn của `llama.cpp`.
* Thêm tệp vào `llama.cpp`.
* Patch CMake của upstream.
* Thay đổi cấu trúc thư mục của upstream.

Toàn bộ quá trình build phải được thực hiện từ bên ngoài thông qua CMake và các giao diện công khai mà upstream cung cấp.

Điều này đảm bảo việc cập nhật phiên bản `llama.cpp` luôn đơn giản và không phát sinh xung đột.

---

## 2.4. Hỗ trợ đa nền tảng

Mọi thành phần của hệ thống phải được thiết kế theo hướng độc lập với hệ điều hành.

Các khác biệt giữa Linux, Windows và macOS phải được cô lập trong các module chuyên trách.

Logic nghiệp vụ không được phụ thuộc trực tiếp vào hệ điều hành.

Việc bổ sung nền tảng mới không được yêu cầu thay đổi kiến trúc tổng thể của hệ thống.

---

## 2.5. Dễ mở rộng

Kiến trúc phải cho phép bổ sung các thành phần mới mà không cần sửa đổi các thành phần hiện có.

Ví dụ:

* Thêm compiler mới.
* Thêm backend mới.
* Thêm generator mới.
* Thêm detector mới.

Việc mở rộng phải được thực hiện thông qua các giao diện đã được đặc tả, không thay đổi luồng xử lý của hệ thống.

---

## 2.6. Có khả năng bảo trì lâu dài

Mọi thành phần phải có:

* Trách nhiệm rõ ràng.
* Giao diện công khai rõ ràng.
* Phạm vi ảnh hưởng được giới hạn.

Một thay đổi trong một module không được yêu cầu sửa đổi nhiều module khác nếu không thực sự cần thiết.

Kiến trúc phải ưu tiên tính ổn định và khả năng bảo trì hơn là tối ưu hóa ngắn hạn.

---

## 2.7. Build có thể tái lập

Cùng một phiên bản mã nguồn, cùng một cấu hình build và cùng một môi trường phải tạo ra cùng một kết quả.

Quá trình build không được phụ thuộc vào:

* Trạng thái trước đó của hệ thống.
* Các tệp sinh ra từ lần build cũ.
* Các giá trị ngẫu nhiên.
* Các cấu hình không được quản lý.

Mọi quyết định trong quá trình build phải được xác định rõ ràng và có thể kiểm tra.

---

## 2.8. Hạn chế phụ thuộc bên ngoài

Hệ thống chỉ sử dụng các thư viện và công cụ thực sự cần thiết.

Ưu tiên sử dụng:

* Thư viện chuẩn của Python.
* Các công cụ hệ thống phổ biến.
* CMake.
* Compiler và generator do môi trường cung cấp.

Không bổ sung phụ thuộc mới nếu chức năng tương đương có thể được thực hiện bằng các thành phần sẵn có.

Việc giảm số lượng phụ thuộc giúp:

* Đơn giản hóa quá trình cài đặt.
* Tăng khả năng tương thích giữa các nền tảng.
* Giảm chi phí bảo trì.
* Giảm rủi ro phát sinh lỗi từ các thư viện bên ngoài.


# Chương 3. Kiến trúc tổng thể

Chương này mô tả kiến trúc tổng thể của hệ thống, trách nhiệm của từng tầng, luồng dữ liệu, luồng thực thi và các quy tắc phụ thuộc giữa các thành phần.

Kiến trúc được định nghĩa trong chương này là kiến trúc chính thức của dự án và là cơ sở cho toàn bộ quá trình phát triển.

---

# 3.1. Kiến trúc nhiều tầng

Hệ thống được thiết kế theo mô hình nhiều tầng (Layered Architecture).

Mỗi tầng chỉ đảm nhiệm **một trách nhiệm duy nhất** và chỉ giao tiếp với tầng kế tiếp thông qua các đối tượng dữ liệu đã được đặc tả.

Kiến trúc tổng thể:

```text
CLI
 │
 ▼
Detect
 │
 ▼
Planner
 │
 ▼
Builder
 │
 ▼
Verify
```

Mỗi tầng hoạt động độc lập và không được thực hiện nhiệm vụ của tầng khác.

---

# 3.2. Vai trò của từng tầng

## CLI

CLI là điểm vào duy nhất của toàn bộ hệ thống.

### Trách nhiệm

* Nhận tham số từ người dùng.
* Kiểm tra tính hợp lệ của tham số.
* Sinh đối tượng `BuildRequest`.
* Điều phối luồng thực thi.
* Hiển thị kết quả cuối cùng.

### Đầu vào

Command Line Arguments.

### Đầu ra

`BuildRequest`

CLI không chứa bất kỳ logic detect, planner hoặc build nào.

---

## Detect

Detect chịu trách nhiệm phát hiện và đánh giá toàn bộ môi trường build hiện tại.

Thông tin cần phát hiện bao gồm:

* Hệ điều hành.
* Compiler.
* Build tools.
* Generator.
* CMake.
* GPU.
* Backend khả dụng.

Ngoài việc phát hiện môi trường, Detect còn chịu trách nhiệm đánh giá khả năng build của hệ thống.

Đối với mỗi thành phần được kiểm tra, Detect phải cung cấp:

* Trạng thái phát hiện.
* Thông tin chi tiết.
* Nguyên nhân nếu không phát hiện được.
* Hướng dẫn khắc phục phù hợp với hệ điều hành hiện tại.

Ví dụ:

* Không tìm thấy compiler → hướng dẫn cài đặt compiler.
* Không tìm thấy CMake → hướng dẫn cài đặt CMake.
* Không tìm thấy Ninja → hướng dẫn cài đặt Ninja hoặc sử dụng generator khác.
* Không tìm thấy CUDA Toolkit → thông báo chỉ có thể build CPU hoặc hướng dẫn cài đặt CUDA.

Detect chỉ đưa ra **gợi ý**.

Detect không được:

* Tự động cài đặt phần mềm.
* Thay đổi môi trường.
* Thực hiện build.
* Lựa chọn compiler.
* Lựa chọn backend.

### Đầu vào

`BuildRequest`

### Đầu ra

`BuildEnvironment`

---

## Planner

Planner chịu trách nhiệm xây dựng cấu hình build.

Planner sử dụng thông tin trong `BuildEnvironment` kết hợp với yêu cầu của người dùng để sinh cấu hình build cuối cùng.

Planner quyết định:

* Compiler.
* Generator.
* Backend.
* Build Type.
* Build Directory.
* CMake Options.
* Environment Variables.

Planner không được:

* Detect lại môi trường.
* Build.
* Gọi compiler.
* Gọi CMake.

Nếu người dùng chỉ định một cấu hình không khả dụng, Planner phải dừng quá trình build và trả về nguyên nhân rõ ràng.

Planner không tự ý thay đổi yêu cầu của người dùng.

### Đầu vào

* `BuildRequest`
* `BuildEnvironment`

### Đầu ra

`BuildConfiguration`

---

## Builder

Builder chịu trách nhiệm thực hiện quá trình build.

Bao gồm:

* Configure.
* Compile.
* Clean.

Builder chỉ thực thi đúng cấu hình đã được Planner sinh ra.

Builder không được:

* Detect.
* Lựa chọn compiler.
* Lựa chọn backend.
* Thay đổi BuildConfiguration.
* Tự động sửa lỗi cấu hình.

Nếu cấu hình build không hợp lệ, Builder phải dừng và trả về lỗi.

### Đầu vào

`BuildConfiguration`

### Đầu ra

`BuildArtifacts`

---

## Verify

Verify chịu trách nhiệm xác nhận kết quả build.

Bao gồm:

* Kiểm tra configure thành công.
* Kiểm tra compile thành công.
* Kiểm tra binary được sinh.
* Kiểm tra các binary yêu cầu.
* Kiểm tra exit code.

Verify không chịu trách nhiệm:

* Build lại.
* Chạy benchmark.
* Chạy mô hình.
* Đánh giá hiệu năng.

### Đầu vào

`BuildArtifacts`

### Đầu ra

`BuildReport`

---

# 3.3. Luồng dữ liệu

Toàn bộ dữ liệu của hệ thống chỉ được truyền theo một chiều.

```text
BuildRequest
        │
        ▼
BuildEnvironment
        │
        ▼
BuildConfiguration
        │
        ▼
BuildArtifacts
        │
        ▼
BuildReport
```

Ý nghĩa của từng đối tượng:

**BuildRequest**

Yêu cầu build do người dùng cung cấp.

**BuildEnvironment**

Thông tin môi trường được Detect phát hiện.

**BuildConfiguration**

Cấu hình build do Planner sinh ra.

**BuildArtifacts**

Các tệp được Builder tạo ra.

**BuildReport**

Kết quả kiểm tra cuối cùng của Verify.

Không tầng nào được sửa đổi dữ liệu của tầng trước ngoài phạm vi trách nhiệm của mình.

---

# 3.4. Luồng thực thi

Toàn bộ chương trình luôn thực hiện theo trình tự cố định.

```text
Khởi động
      │
      ▼
Đọc tham số CLI
      │
      ▼
Sinh BuildRequest
      │
      ▼
Detect Environment
      │
      ▼
Sinh BuildEnvironment
      │
      ▼
Planner
      │
      ▼
Sinh BuildConfiguration
      │
      ▼
Configure
      │
      ▼
Compile
      │
      ▼
Verify
      │
      ▼
Sinh BuildReport
      │
      ▼
Kết thúc
```

Nếu một bước thất bại, chương trình dừng tại bước đó và trả về:

* Nguyên nhân.
* Vị trí xảy ra lỗi.
* Hướng dẫn khắc phục (nếu có).

Các bước phía sau không được tiếp tục thực hiện.

---

# 3.5. Quan hệ phụ thuộc giữa các tầng

Quan hệ phụ thuộc của hệ thống luôn theo một chiều.

```text
CLI
 │
 ▼
Detect
 │
 ▼
Planner
 │
 ▼
Builder
 │
 ▼
Verify
```

Các quy tắc bắt buộc:

* CLI được phép gọi các API công khai của Detect, Planner, Builder và Verify.
* Detect không được phụ thuộc vào Planner, Builder hoặc Verify.
* Planner chỉ được phụ thuộc vào `BuildEnvironment`.
* Builder chỉ được phụ thuộc vào `BuildConfiguration`.
* Verify chỉ được phụ thuộc vào `BuildArtifacts`.
* Không tầng nào được import ngược lên tầng phía trên.
* Không tồn tại phụ thuộc vòng (Circular Dependency).
* Mọi giao tiếp giữa các tầng phải thông qua các API công khai và các đối tượng dữ liệu đã được đặc tả.

Nghiêm cấm:

* Planner gọi trực tiếp detector.
* Builder tự detect môi trường.
* Verify tự build lại.
* Builder tự thay đổi cấu hình build.
* Bất kỳ module nào truy cập trực tiếp trạng thái nội bộ của tầng khác.

Việc tuân thủ các quy tắc trên đảm bảo hệ thống luôn có cấu trúc rõ ràng, dễ kiểm thử, dễ bảo trì và có thể mở rộng mà không làm thay đổi kiến trúc tổng thể.



# Chương 4. Cấu trúc dự án

Chương này mô tả cấu trúc thư mục, vai trò của từng thành phần và trách nhiệm của từng tệp trong hệ thống.

Cấu trúc này là chuẩn chính thức của dự án và là cơ sở để tổ chức toàn bộ mã nguồn.

---

# 4.1. Cấu trúc thư mục

```text
llama-cpp-builder/

├── llama.cpp/                     # Repository upstream (không chỉnh sửa)
│
├── build.py                       # Điểm vào duy nhất của chương trình
│
├── builders/
│   │
│   ├── detect/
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
│   │   ├── backend.py
│   │   ├── compiler.py
│   │   ├── generator.py
│   │   └── configuration.py
│   │
│   ├── build/
│   │   ├── configure.py
│   │   ├── compile.py
│   │   ├── verify.py
│   │   └── clean.py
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
├── README.md
├── DESIGN.md
├── ARCHITECTURE.md
├── CONTRIBUTING.md
├── requirements.txt
└── .gitignore
```

---

# 4.2. Vai trò từng thư mục

## builders/

Thư mục chứa toàn bộ mã nguồn của hệ thống.

Đây là nơi triển khai toàn bộ logic của dự án.

Không chứa:

* dữ liệu build
* log
* file sinh ra trong quá trình chạy

---

## builders/detect/

Triển khai tầng Detect.

Trách nhiệm:

* Phát hiện môi trường.
* Đánh giá khả năng build.
* Đưa ra gợi ý nếu thiếu thành phần.

Không được:

* Build.
* Chọn compiler.
* Chọn backend.
* Thay đổi môi trường.

Đầu ra duy nhất:

```text
BuildEnvironment
```

---

## builders/planner/

Triển khai tầng Planner.

Trách nhiệm:

* Phân tích BuildEnvironment.
* Quyết định compiler.
* Quyết định backend.
* Quyết định generator.
* Sinh BuildConfiguration.

Không được:

* Detect.
* Build.
* Chạy CMake.

Đầu ra duy nhất:

```text
BuildConfiguration
```

---

## builders/build/

Triển khai tầng Builder.

Trách nhiệm:

* Configure.
* Compile.
* Verify.
* Clean.

Không được:

* Detect.
* Thay đổi BuildConfiguration.
* Quyết định backend.
* Quyết định compiler.

Đầu ra:

```text
BuildArtifacts
```

---

## builders/utils/

Chứa các thành phần dùng chung.

Bao gồm:

* Wrapper cho subprocess.
* Logger.
* In thông tin.
* Thực thi command.

Utilities không chứa business logic.

Utilities không được phụ thuộc vào Planner hoặc Builder.

---

## output/

Chứa toàn bộ dữ liệu sinh ra trong quá trình chạy.

Bao gồm:

* Build Directory.
* Build Logs.

Không lưu mã nguồn.

Không lưu cấu hình.

Thư mục này có thể xóa hoàn toàn mà không ảnh hưởng đến dự án.

---

# 4.3. Vai trò từng tệp

## build.py

Điểm vào duy nhất của toàn bộ chương trình.

Trách nhiệm:

* Đọc CLI.
* Sinh BuildRequest.
* Điều phối toàn bộ luồng thực thi.

Không chứa business logic.

---

## detect/common.py

Định nghĩa các lớp dữ liệu và thành phần dùng chung cho tầng Detect.

Ví dụ:

* DetectionResult.

---

## detect/system.py

Phát hiện thông tin hệ thống.

Bao gồm:

* OS.
* CPU.
* Memory.
* Architecture.
* Hostname.

Đầu ra:

```text
SystemResult
```

---

## detect/compiler.py

Phát hiện compiler.

Bao gồm:

* GCC.
* Clang.
* Apple Clang.
* MSVC.
* MinGW.

Đầu ra:

```text
CompilerResult
```

---

## detect/tool.py

Phát hiện build tools.

Bao gồm:

* Git.
* Python.
* CMake.
* Ninja.
* Make.

Đầu ra:

```text
ToolResult
```

---

## detect/generator.py

Phát hiện Build Generator.

Bao gồm:

* Ninja.
* Unix Makefiles.
* Visual Studio.

Đầu ra:

```text
GeneratorResult
```

---

## detect/cmake.py

Phát hiện CMake.

Bao gồm:

* Version.
* Path.

Đầu ra:

Thông tin CMake được bổ sung vào `ToolResult`.

---

## detect/gpu.py

Phát hiện GPU.

Bao gồm:

* NVIDIA.
* AMD.
* Intel.
* Apple.

Đồng thời xác định các backend khả dụng.

Đầu ra:

```text
GPUResult
```

---

## detect/environment.py

Điểm tổng hợp của tầng Detect.

Gọi toàn bộ detector và sinh:

```text
BuildEnvironment
```

Đây là API công khai duy nhất của tầng Detect.

---

## planner/compiler.py

Lựa chọn compiler phù hợp.

Đầu vào:

```text
BuildEnvironment
```

Đầu ra:

Compiler.

---

## planner/generator.py

Lựa chọn Build Generator.

Đầu vào:

```text
BuildEnvironment
```

Đầu ra:

Generator.

---

## planner/backend.py

Lựa chọn Backend.

Đầu vào:

```text
BuildEnvironment
```

Đầu ra:

Backend.

---

## planner/configuration.py

Sinh BuildConfiguration.

Đây là điểm tổng hợp của tầng Planner.

Đầu vào:

```text
BuildEnvironment
```

Đầu ra:

```text
BuildConfiguration
```

---

## build/configure.py

Sinh lệnh Configure và thực hiện CMake Configure.

Đầu ra:

Configure thành công hoặc lỗi.

---

## build/compile.py

Thực hiện biên dịch.

Đầu vào:

```text
BuildConfiguration
```

Đầu ra:

```text
BuildArtifacts
```

---

## build/verify.py

Kiểm tra kết quả build.

Bao gồm:

* Binary.
* Exit Code.
* Build thành công.

Đầu ra:

```text
BuildReport
```

---

## build/clean.py

Xóa thư mục build theo yêu cầu.

Không xóa mã nguồn.

---

## utils/command.py

Thực thi command của hệ điều hành.

---

## utils/process.py

Wrapper cho `subprocess`.

Chuẩn hóa việc tạo tiến trình, đọc đầu ra và xử lý mã trả về.

---

## utils/printer.py

Hiển thị thông tin ra màn hình.

Bao gồm:

* Status.
* Warning.
* Error.
* Summary.

Không chứa logic xử lý.

---

## utils/logger.py

Ghi log của hệ thống.

Quản lý:

* Build Log.
* Configure Log.
* Error Log.

Không quyết định nội dung log.

---

## Quy tắc tổ chức mã nguồn

Toàn bộ mã nguồn phải tuân thủ các nguyên tắc sau:

* Mỗi tệp chỉ đảm nhiệm một trách nhiệm duy nhất.
* Mỗi module chỉ có một API công khai chính.
* Không tồn tại phụ thuộc vòng giữa các module.
* Không module nào được truy cập trực tiếp trạng thái nội bộ của module khác.
* Mọi giao tiếp giữa các tầng phải thông qua các đối tượng dữ liệu đã được định nghĩa trong Chương 6.
* Không được thêm mã nguồn vào thư mục `llama.cpp`.
* Mọi tệp sinh ra trong quá trình chạy phải nằm trong thư mục `output/`.

---

# Chương 5. Hợp đồng của các Module (Module Contracts)

Chương này định nghĩa hợp đồng (Contract) của từng module trong hệ thống.

Hợp đồng là tập các quy tắc bắt buộc mà mọi module phải tuân thủ trong suốt vòng đời của dự án.

Mục tiêu của chương này là:

* Xác định rõ trách nhiệm của từng module.
* Ngăn chặn việc chồng chéo chức năng.
* Đảm bảo kiến trúc nhiều tầng luôn được duy trì.
* Giảm phụ thuộc giữa các module.
* Đảm bảo khả năng mở rộng và bảo trì lâu dài.

Mọi module trong hệ thống đều phải được mô tả theo cùng một cấu trúc dưới đây.

---

# 5.1. Trách nhiệm (Responsibility)

Mỗi module chỉ được phép thực hiện **một nhóm chức năng duy nhất**.

Một module không được đồng thời đảm nhiệm nhiều vai trò thuộc các tầng kiến trúc khác nhau.

Ví dụ:

* Detect chỉ phát hiện môi trường.
* Planner chỉ xây dựng cấu hình build.
* Builder chỉ thực hiện build.
* Utils chỉ cung cấp các hàm hỗ trợ.

Nếu một chức năng không thuộc trách nhiệm của module thì phải được chuyển sang module phù hợp.

---

# 5.2. Được phép làm (Allowed)

Mỗi module chỉ được thực hiện các chức năng thuộc trách nhiệm của mình.

Ví dụ:

### Detect

Được phép:

* Đọc thông tin hệ thống.
* Phát hiện compiler.
* Phát hiện GPU.
* Phát hiện CMake.
* Kiểm tra build tools.
* Sinh gợi ý khi thiếu thành phần.

### Planner

Được phép:

* Phân tích BuildEnvironment.
* Lựa chọn compiler.
* Lựa chọn backend.
* Lựa chọn generator.
* Sinh BuildConfiguration.

### Builder

Được phép:

* Configure.
* Compile.
* Clean.
* Sinh BuildArtifacts.

### Verify

Được phép:

* Kiểm tra kết quả build.
* Sinh BuildReport.

### Utils

Được phép:

* Thực thi command.
* Quản lý process.
* Ghi log.
* Hiển thị thông tin.

---

# 5.3. Không được phép làm (Forbidden)

Một module không được thực hiện chức năng thuộc module khác.

Ví dụ:

### Detect

Không được:

* Build.
* Chọn compiler.
* Chọn backend.
* Chạy CMake.
* Thay đổi hệ thống.
* Cài đặt phần mềm.

### Planner

Không được:

* Detect lại môi trường.
* Build.
* Gọi compiler.
* Gọi CMake.

### Builder

Không được:

* Detect.
* Thay đổi BuildConfiguration.
* Quyết định compiler.
* Quyết định backend.
* Tự sửa lỗi cấu hình.

### Verify

Không được:

* Build lại.
* Detect.
* Benchmark.
* Chạy mô hình.

### Utils

Không được:

* Chứa business logic.
* Truy cập BuildEnvironment.
* Quyết định cấu hình build.

---

# 5.4. Đầu vào (Input)

Mỗi module chỉ được nhận các đối tượng dữ liệu đã được định nghĩa trong Chương 6.

Không truyền dữ liệu dưới dạng biến rời rạc.

| Module  | Đầu vào                |
| ------- | ---------------------- |
| Detect  | BuildRequest           |
| Planner | BuildEnvironment       |
| Builder | BuildConfiguration     |
| Verify  | BuildArtifacts         |
| Utils   | Tham số của hàm hỗ trợ |

Module không được đọc trực tiếp trạng thái nội bộ của module khác.

---

# 5.5. Đầu ra (Output)

Mỗi module chỉ được sinh đúng một đối tượng đầu ra.

| Module  | Đầu ra                 |
| ------- | ---------------------- |
| Detect  | BuildEnvironment       |
| Planner | BuildConfiguration     |
| Builder | BuildArtifacts         |
| Verify  | BuildReport            |
| Utils   | Giá trị phục vụ nội bộ |

Module không được trả về nhiều đối tượng có cùng ý nghĩa.

---

# 5.6. Side Effects

Side Effect là mọi thay đổi xảy ra ngoài giá trị trả về của hàm.

Quy định:

### Detect

Được phép:

* Đọc thông tin hệ thống.

Không được:

* Thay đổi môi trường.
* Tạo thư mục build.
* Tạo file cấu hình.
* Cài đặt phần mềm.

### Planner

Không được tạo bất kỳ Side Effect nào.

Planner chỉ xử lý dữ liệu trong bộ nhớ.

### Builder

Được phép:

* Sinh thư mục build.
* Sinh binary.
* Sinh log.
* Gọi CMake.
* Gọi compiler.

### Verify

Chỉ được đọc kết quả build.

Không được thay đổi bất kỳ file nào.

### Utils

Chỉ được tạo Side Effect đúng với mục đích của hàm hỗ trợ.

Ví dụ:

* Logger ghi log.
* Command thực thi tiến trình.

Không được phát sinh Side Effect ngoài phạm vi đó.

---

# 5.7. Module được phép phụ thuộc

Quan hệ phụ thuộc chỉ được theo một chiều.

| Module  | Được phép phụ thuộc                                      |
| ------- | -------------------------------------------------------- |
| CLI     | Detect, Planner, Builder, Verify                         |
| Detect  | Utils                                                    |
| Planner | Detect, Utils                                            |
| Builder | Utils                                                    |
| Verify  | Utils                                                    |
| Utils   | Thư viện chuẩn và thư viện bên thứ ba được dự án sử dụng |

Mọi phụ thuộc phải đi qua API công khai.

---

# 5.8. Module không được phép phụ thuộc

Các phụ thuộc dưới đây bị nghiêm cấm.

### Detect

Không được phụ thuộc:

* Planner.
* Builder.
* Verify.

### Planner

Không được phụ thuộc:

* Builder.
* Verify.

Planner chỉ sử dụng BuildEnvironment do Detect sinh ra.

### Builder

Không được phụ thuộc:

* Detect.
* Planner.

Builder chỉ sử dụng BuildConfiguration.

### Verify

Không được phụ thuộc:

* Detect.
* Planner.
* Builder.

Verify chỉ sử dụng BuildArtifacts.

### Utils

Không được phụ thuộc:

* Detect.
* Planner.
* Builder.
* Verify.

Utils phải độc lập hoàn toàn với business logic.

---

# Quy tắc bắt buộc

Mọi module trong hệ thống phải tuân thủ các quy tắc sau:

* Chỉ thực hiện đúng trách nhiệm đã được định nghĩa.
* Không thực hiện chức năng của module khác.
* Không truy cập trực tiếp trạng thái nội bộ của module khác.
* Chỉ giao tiếp thông qua các đối tượng dữ liệu được định nghĩa trong Chương 6.
* Chỉ sử dụng các API công khai của module khác.
* Không tạo phụ thuộc vòng (Circular Dependency).
* Không phát sinh Side Effect ngoài phạm vi trách nhiệm.
* Không tự ý thay đổi dữ liệu đầu vào.
* Không tự ý sửa lỗi hoặc thay đổi quyết định của module trước.

Việc tuân thủ các hợp đồng trên là yêu cầu bắt buộc đối với mọi thành phần của hệ thống nhằm đảm bảo kiến trúc luôn nhất quán, dễ kiểm thử, dễ mở rộng và dễ bảo trì.

# Chương 6. Mô hình dữ liệu

Chương này định nghĩa toàn bộ các đối tượng dữ liệu được sử dụng trong hệ thống.

Các đối tượng này là hợp đồng (Contract) giữa các tầng của kiến trúc.

Mọi giao tiếp giữa các tầng chỉ được thực hiện thông qua các đối tượng được định nghĩa trong chương này.

Không truyền dữ liệu dưới dạng biến rời rạc.

---

# 6.1. DetectionResult

Là lớp cơ sở của mọi kết quả Detect.

Mục đích:

* Chuẩn hóa trạng thái detect.
* Chuẩn hóa thông báo.
* Chuẩn hóa hướng dẫn khắc phục.

## Thuộc tính

| Trường     | Kiểu       | Ý nghĩa                                 |
| ---------- | ---------- | --------------------------------------- |
| found      | bool       | Có phát hiện thành công hay không       |
| message    | str        | Mô tả kết quả detect                    |
| suggestion | str | None | Hướng dẫn khắc phục nếu detect thất bại |

---

# 6.2. SystemResult

Kế thừa `DetectionResult`.

Chứa thông tin của hệ thống hiện tại.

## Thuộc tính

| Trường       | Kiểu  |
| ------------ | ----- |
| os           | str   |
| os_version   | str   |
| architecture | str   |
| cpu          | str   |
| memory_gb    | float |
| cpu_threads  | int   |
| hostname     | str   |

---

# 6.3. Compiler

Thông tin của một compiler.

## Thuộc tính

| Trường  | Kiểu |
| ------- | ---- |
| name    | str  |
| version | str  |
| path    | str  |

Ví dụ:

* GCC
* Clang
* Apple Clang
* MSVC
* MinGW

---

# 6.4. CompilerResult

Kế thừa `DetectionResult`.

Danh sách compiler trên hệ thống.

## Thuộc tính

| Trường    | Kiểu            |
| --------- | --------------- |
| available | list[Compiler]  |
| selected  | Compiler | None |

`available` chứa toàn bộ compiler được phát hiện.

`selected` là compiler mặc định của hệ thống hoặc compiler đã được Planner lựa chọn.

---

# 6.5. Tool

Thông tin của một công cụ.

## Thuộc tính

| Trường  | Kiểu |
| ------- | ---- |
| name    | str  |
| version | str  |
| path    | str  |

Ví dụ:

* Git
* Python
* CMake
* Ninja
* Make

---

# 6.6. ToolResult

Kế thừa `DetectionResult`.

## Thuộc tính

| Trường    | Kiểu       |
| --------- | ---------- |
| available | list[Tool] |

---

# 6.7. Generator

Thông tin Build Generator.

## Thuộc tính

| Trường  | Kiểu |
| ------- | ---- |
| name    | str  |
| version | str  |
| path    | str  |

Ví dụ:

* Ninja
* Unix Makefiles
* Visual Studio

---

# 6.8. GeneratorResult

Kế thừa `DetectionResult`.

## Thuộc tính

| Trường    | Kiểu             |
| --------- | ---------------- |
| available | list[Generator]  |
| selected  | Generator | None |

---

# 6.9. GPU

Thông tin của một GPU.

## Thuộc tính

| Trường             | Kiểu      |
| ------------------ | --------- |
| vendor             | str       |
| model              | str       |
| architecture       | str       |
| memory_gb          | float     |
| driver_version     | str       |
| toolkit_version    | str       |
| supported_backends | list[str] |

Ví dụ `supported_backends`

* CUDA
* Vulkan
* ROCm
* SYCL
* Metal

---

# 6.10. GPUResult

Kế thừa `DetectionResult`.

## Thuộc tính

| Trường    | Kiểu       |
| --------- | ---------- |
| available | list[GPU]  |
| selected  | GPU | None |

Nếu không có GPU phù hợp thì `selected` có thể bằng `None`.

---

# 6.11. BuildRequest

Đối tượng sinh ra từ CLI.

Đây là yêu cầu build ban đầu của người dùng.

## Thuộc tính

| Trường           | Kiểu       |
| ---------------- | ---------- |
| compiler         | str | None |
| backend          | str | None |
| generator        | str | None |
| build_type       | str        |
| jobs             | int | None |
| clean            | bool       |
| verbose          | bool       |
| source_directory | str        |
| build_directory  | str        |

Nếu người dùng không chỉ định giá trị thì Planner sẽ tự lựa chọn.

---

# 6.12. BuildEnvironment

Đây là đầu ra duy nhất của tầng Detect.

BuildEnvironment chứa toàn bộ trạng thái môi trường trước khi Planner hoạt động.

## Thuộc tính

| Trường     | Kiểu            |
| ---------- | --------------- |
| request    | BuildRequest    |
| system     | SystemResult    |
| compilers  | CompilerResult  |
| tools      | ToolResult      |
| generators | GeneratorResult |
| gpu        | GPUResult       |

BuildEnvironment không chứa bất kỳ quyết định build nào.

---

# 6.13. Backend

Mô tả backend sẽ sử dụng để build.

## Thuộc tính

| Trường      | Kiểu |
| ----------- | ---- |
| name        | str  |
| description | str  |

Ví dụ:

* CPU
* CUDA
* Vulkan
* ROCm
* SYCL
* Metal

Backend chỉ mô tả backend.

Backend không chứa CMake Options hoặc Environment Variables.

---

# 6.14. BuildConfiguration

Đầu ra của Planner.

Đầu vào duy nhất của Builder.

## Thuộc tính

| Trường                | Kiểu           |
| --------------------- | -------------- |
| compiler              | Compiler       |
| generator             | Generator      |
| backend               | Backend        |
| build_type            | str            |
| source_directory      | str            |
| build_directory       | str            |
| install_directory     | str | None     |
| jobs                  | int            |
| targets               | list[str]      |
| cmake_options         | list[str]      |
| environment_variables | dict[str, str] |
| clean_before_build    | bool           |
| verbose               | bool           |

Builder phải thực hiện đúng BuildConfiguration và không được tự ý thay đổi bất kỳ trường nào.

---

# 6.15. BuildArtifacts

Đầu ra của Builder.

Đầu vào duy nhất của Verify.

## Thuộc tính

| Trường          | Kiểu      |
| --------------- | --------- |
| success         | bool      |
| binaries        | list[str] |
| libraries       | list[str] |
| build_directory | str       |
| configure_log   | str       |
| build_log       | str       |
| exit_code       | int       |
| warnings        | list[str] |
| errors          | list[str] |
| elapsed_time    | float     |

BuildArtifacts chỉ phản ánh kết quả build, không đánh giá build đúng hay sai.

---

# 6.16. BuildReport

Đầu ra cuối cùng của toàn bộ hệ thống.

Được sinh bởi tầng Verify.

## Thuộc tính

| Trường            | Kiểu      |
| ----------------- | --------- |
| success           | bool      |
| message           | str       |
| verified_binaries | list[str] |
| missing_binaries  | list[str] |
| warnings          | list[str] |
| errors            | list[str] |
| elapsed_time      | float     |

BuildReport là đối tượng cuối cùng được trả về cho CLI để hiển thị cho người dùng.


---

# Chương 7. Tầng Detect

Tầng Detect chịu trách nhiệm thu thập, phân tích và đánh giá toàn bộ môi trường build hiện tại.

Đây là tầng đầu tiên của hệ thống và là nguồn dữ liệu duy nhất cho Planner.

Detect không được thực hiện bất kỳ quyết định build nào.

Đầu vào của tầng Detect là `BuildRequest`.

Đầu ra duy nhất là `BuildEnvironment`.

---

# 7.1. Quy tắc chung

Tất cả detector trong hệ thống phải tuân thủ các quy tắc sau.

## Chức năng

* Phát hiện thông tin môi trường.
* Kiểm tra tính sẵn sàng của môi trường.
* Thu thập thông tin phục vụ quá trình build.
* Đưa ra hướng dẫn nếu thiếu thành phần cần thiết.

## Không được

* Build.
* Configure.
* Compile.
* Verify.
* Quyết định compiler.
* Quyết định backend.
* Thay đổi môi trường.
* Tự động cài đặt phần mềm.
* Thay đổi BuildRequest.

## API

Mỗi detector chỉ có **một API công khai**.

Tên API phải tuân theo quy tắc:

```text
detect_xxx()
```

Không sử dụng các tên khác như:

* get_xxx()
* check_xxx()
* find_xxx()

## Kết quả

Mọi detector đều phải trả về một đối tượng kế thừa `DetectionResult`.

Nếu detect thất bại phải:

* Mô tả nguyên nhân.
* Đưa ra hướng dẫn khắc phục.

Không được phát sinh Exception đối với các trường hợp môi trường chưa đáp ứng yêu cầu.

Exception chỉ được sử dụng khi xảy ra lỗi nội bộ của detector.

---

# 7.2. Detect System

## Chức năng

Thu thập thông tin hệ điều hành và phần cứng.

## API

```text
detect_system() -> SystemResult
```

## Đầu vào

Không có.

## Đầu ra

`SystemResult`

Bao gồm:

* Operating System
* Version
* Architecture
* CPU
* Memory
* CPU Threads
* Hostname

## Điều kiện lỗi

* Không đọc được thông tin hệ thống.
* Không xác định được hệ điều hành.

## Quy tắc hoạt động

* Không sử dụng lệnh đặc thù của một hệ điều hành nếu có thể sử dụng thư viện chuẩn.
* Chỉ thu thập thông tin phục vụ build.
* Không thu thập thông tin không liên quan.

---

# 7.3. Detect Compiler

## Chức năng

Phát hiện toàn bộ compiler khả dụng.

## API

```text
detect_compilers() -> CompilerResult
```

## Đầu vào

Không có.

## Đầu ra

`CompilerResult`

Bao gồm:

* Danh sách compiler.
* Compiler mặc định của môi trường.

## Điều kiện lỗi

Không phát hiện được compiler hỗ trợ.

## Quy tắc hoạt động

* Phát hiện tất cả compiler được hỗ trợ.
* Không tự lựa chọn compiler tối ưu.
* Nếu không có compiler phải đưa ra hướng dẫn cài đặt phù hợp với hệ điều hành.

---

# 7.4. Detect Tool

## Chức năng

Phát hiện các công cụ cần thiết cho quá trình build.

## API

```text
detect_tools() -> ToolResult
```

## Đầu vào

Không có.

## Đầu ra

`ToolResult`

Bao gồm:

* Git
* Python
* CMake
* Ninja
* Make

## Điều kiện lỗi

Thiếu một hoặc nhiều công cụ cần thiết.

## Quy tắc hoạt động

* Kiểm tra sự tồn tại.
* Kiểm tra phiên bản nếu cần.
* Đưa ra hướng dẫn cài đặt tương ứng.

Không tự động cài đặt.

---

# 7.5. Detect Generator

## Chức năng

Phát hiện Build Generator khả dụng.

## API

```text
detect_generators() -> GeneratorResult
```

## Đầu vào

Không có.

## Đầu ra

`GeneratorResult`

Bao gồm:

* Ninja
* Unix Makefiles
* Visual Studio

## Điều kiện lỗi

Không phát hiện được Generator hỗ trợ.

## Quy tắc hoạt động

* Phát hiện toàn bộ Generator.
* Không quyết định Generator sẽ sử dụng.

---

# 7.6. Detect CMake

## Chức năng

Phát hiện CMake.

## API

```text
detect_cmake() -> Tool
```

## Đầu vào

Không có.

## Đầu ra

Thông tin CMake được bổ sung vào `ToolResult`.

## Điều kiện lỗi

* Không tìm thấy CMake.
* Phiên bản không đáp ứng yêu cầu tối thiểu.

## Quy tắc hoạt động

* Kiểm tra đường dẫn.
* Kiểm tra phiên bản.
* Đưa ra hướng dẫn nâng cấp nếu cần.

---

# 7.7. Detect GPU

## Chức năng

Phát hiện GPU và các backend hỗ trợ.

## API

```text
detect_gpu() -> GPUResult
```

## Đầu vào

Không có.

## Đầu ra

`GPUResult`

Bao gồm:

* GPU khả dụng.
* Driver.
* Toolkit.
* Backend được hỗ trợ.

## Điều kiện lỗi

* Không phát hiện GPU.
* Driver không hợp lệ.
* Toolkit không tồn tại.

## Quy tắc hoạt động

* Không yêu cầu phải có GPU.
* Nếu không có GPU, Detect vẫn phải hoạt động bình thường.
* Nếu GPU không hỗ trợ backend mong muốn phải đưa ra hướng dẫn hoặc thông báo có thể build bằng CPU.

---

# 7.8. Detect Environment

Đây là detector tổng hợp của toàn bộ tầng Detect.

Là API công khai duy nhất được tầng CLI sử dụng.

## Chức năng

Điều phối toàn bộ các detector và tạo `BuildEnvironment`.

## API

```text
detect_environment(
    request: BuildRequest
) -> BuildEnvironment
```

## Đầu vào

`BuildRequest`

## Đầu ra

`BuildEnvironment`

Bao gồm:

* SystemResult
* CompilerResult
* ToolResult
* GeneratorResult
* GPUResult

## Điều kiện lỗi

Không có.

Nếu một detector thất bại, Detect Environment vẫn phải tiếp tục thực hiện các detector còn lại.

Mọi trạng thái lỗi đều được lưu trong đối tượng kết quả của detector tương ứng.

## Quy tắc hoạt động

* Gọi từng detector độc lập.
* Không dừng khi một detector thất bại.
* Không sửa kết quả của detector.
* Không thực hiện bất kỳ quyết định build nào.
* Chỉ tổng hợp kết quả thành `BuildEnvironment`.

---

# Quy tắc bắt buộc của tầng Detect

* Mọi detector phải độc lập với nhau.
* Mỗi detector chỉ có một API công khai.
* Mỗi detector chỉ chịu trách nhiệm cho một loại thông tin.
* Không detector nào được gọi Planner hoặc Builder.
* Không detector nào được thay đổi môi trường hệ thống.
* Mọi lỗi phát hiện được phải được biểu diễn thông qua `DetectionResult`.
* Mọi hướng dẫn khắc phục phải được trả về dưới dạng văn bản trong `suggestion`.
* Tầng Detect phải luôn tạo được `BuildEnvironment`, kể cả khi một hoặc nhiều detector không phát hiện thành công.


# Chương 8. Tầng Planner

Planner là tầng chịu trách nhiệm xây dựng cấu hình build cuối cùng dựa trên yêu cầu của người dùng và thông tin môi trường do tầng Detect cung cấp.

Planner **không phát hiện môi trường**, **không thực hiện build** và **không thay đổi hệ thống**.

Đầu vào duy nhất của Planner là `BuildEnvironment`.

Đầu ra duy nhất của Planner là `BuildConfiguration`.

---

# 8.1. Vai trò

Planner có nhiệm vụ chuyển đổi thông tin môi trường thành một cấu hình build đầy đủ và hợp lệ.

Planner chịu trách nhiệm:

* Phân tích `BuildEnvironment`.
* Kiểm tra yêu cầu của người dùng trong `BuildRequest`.
* Lựa chọn Compiler.
* Lựa chọn Build Generator.
* Lựa chọn Backend.
* Xác định Build Type.
* Xác định Build Directory.
* Sinh các tùy chọn CMake.
* Sinh các biến môi trường cần thiết.
* Tạo `BuildConfiguration`.

Planner không chịu trách nhiệm:

* Detect môi trường.
* Thực hiện Configure.
* Thực hiện Compile.
* Kiểm tra kết quả build.
* Thay đổi môi trường hệ thống.

Planner không được sửa đổi dữ liệu trong `BuildEnvironment`.

---

# 8.2. Chính sách lựa chọn Compiler

Planner xác định compiler sẽ sử dụng theo thứ tự ưu tiên sau.

## Trường hợp người dùng chỉ định compiler

Nếu `BuildRequest.compiler` được chỉ định:

* Planner kiểm tra compiler có tồn tại trong `CompilerResult.available`.
* Nếu tồn tại, sử dụng compiler đó.
* Nếu không tồn tại, Planner dừng và trả về lỗi.

Planner không tự động thay thế bằng compiler khác.

---

## Trường hợp không chỉ định compiler

Nếu người dùng không chỉ định:

* Planner sử dụng compiler mặc định trong `CompilerResult.selected`.

Nếu không có compiler khả dụng:

* Planner dừng quá trình build.
* Trả về thông báo lỗi.
* Hiển thị hướng dẫn cài đặt từ Detector.

---

# 8.3. Chính sách lựa chọn Generator

Planner xác định Build Generator theo thứ tự sau.

## Người dùng chỉ định Generator

Nếu Generator tồn tại:

* Sử dụng Generator đó.

Nếu không tồn tại:

* Dừng quá trình build.
* Báo lỗi.

Không tự động thay thế bằng Generator khác.

---

## Không chỉ định Generator

Planner sử dụng Generator mặc định trong `GeneratorResult.selected`.

Nếu không có Generator khả dụng:

* Dừng quá trình build.
* Báo lỗi.

---

# 8.4. Chính sách lựa chọn Backend

Planner lựa chọn Backend theo nguyên tắc sau.

## Người dùng chỉ định Backend

Nếu Backend được hỗ trợ bởi môi trường hiện tại:

* Sử dụng Backend đó.

Nếu không được hỗ trợ:

* Dừng quá trình build.
* Báo lỗi rõ ràng.

Planner không tự động chuyển sang Backend khác.

---

## Không chỉ định Backend

Planner lựa chọn Backend theo thứ tự ưu tiên:

```text id="t6dys4"
CUDA

↓

ROCm

↓

Metal

↓

SYCL

↓

Vulkan

↓

CPU
```

Backend đầu tiên đáp ứng đầy đủ yêu cầu sẽ được lựa chọn.

Nếu không có Backend tăng tốc khả dụng:

* Planner sử dụng CPU.

CPU luôn được xem là Backend mặc định.

---

# 8.5. Chính sách Build Type

Planner xác định Build Type theo quy tắc sau.

Nếu người dùng chỉ định:

* Sử dụng đúng Build Type đó.

Nếu không chỉ định:

* Mặc định sử dụng:

```text id="z98qcw"
Release
```

Các Build Type được hỗ trợ:

* Debug
* Release
* RelWithDebInfo
* MinSizeRel

Nếu Build Type không hợp lệ:

* Dừng quá trình build.

---

# 8.6. Chính sách Build Directory

Planner xác định thư mục build.

Nếu người dùng chỉ định:

* Sử dụng thư mục đó.

Nếu không chỉ định:

```text id="6mx2o3"
output/build
```

Thư mục build:

* Không được nằm trong `llama.cpp`.
* Có thể được tạo mới nếu chưa tồn tại.
* Có thể được xóa khi người dùng yêu cầu Clean Build.

Planner không tạo thư mục.

Planner chỉ xác định đường dẫn.

---

# 8.7. Sinh BuildConfiguration

Sau khi hoàn thành toàn bộ các bước trên, Planner sinh đối tượng `BuildConfiguration`.

Đối tượng này phải chứa đầy đủ:

* Compiler.
* Generator.
* Backend.
* Build Type.
* Source Directory.
* Build Directory.
* Install Directory (nếu có).
* Build Targets.
* CMake Options.
* Environment Variables.
* Số luồng build.
* Clean Build.
* Verbose Build.

`BuildConfiguration` phải là một cấu hình build hoàn chỉnh.

Builder không được:

* Thêm trường mới.
* Thay đổi giá trị.
* Tự động sửa cấu hình.

Builder chỉ được phép sử dụng nguyên trạng `BuildConfiguration`.

---

# Quy tắc bắt buộc của tầng Planner

* Planner chỉ nhận `BuildEnvironment`.
* Planner chỉ sinh `BuildConfiguration`.
* Planner không Detect.
* Planner không Build.
* Planner không Verify.
* Planner không thay đổi dữ liệu trong `BuildEnvironment`.
* Planner không tự động thay đổi yêu cầu do người dùng chỉ định.
* Mọi quyết định của Planner phải dựa trên dữ liệu do Detect cung cấp.
* Mọi lỗi trong quá trình lập kế hoạch phải được phát hiện trước khi chuyển sang Builder.
* `BuildConfiguration` là cấu hình build cuối cùng và là đầu vào duy nhất của Builder.


# Chương 9. Tầng Build

Tầng Build chịu trách nhiệm thực hiện toàn bộ quá trình build dựa trên cấu hình do Planner tạo ra.

Builder không thực hiện bất kỳ quyết định nào về cấu hình build. Mọi thông tin cần thiết đều được lấy từ `BuildConfiguration`.

Đầu vào duy nhất của tầng Build là `BuildConfiguration`.

Đầu ra của tầng Build là `BuildArtifacts`, sau đó được chuyển sang tầng Verify để tạo `BuildReport`.

---

# 9.1. Configure

Configure là bước chuẩn bị hệ thống build thông qua CMake.

## Chức năng

* Tạo thư mục build nếu chưa tồn tại.
* Sinh hệ thống build từ `BuildConfiguration`.
* Thiết lập Compiler.
* Thiết lập Generator.
* Thiết lập Backend.
* Thiết lập Build Type.
* Thiết lập các tùy chọn CMake.
* Thiết lập các biến môi trường cần thiết.

## Đầu vào

`BuildConfiguration`

## Đầu ra

* Hệ thống build được sinh trong Build Directory.
* Configure Log.

## Điều kiện lỗi

Configure thất bại nếu:

* Không thực thi được CMake.
* Compiler không hoạt động.
* Generator không hợp lệ.
* Backend không được hỗ trợ.
* Source Directory không tồn tại.
* CMake trả về Exit Code khác 0.

Nếu Configure thất bại:

* Dừng quá trình build.
* Ghi log.
* Trả về nguyên nhân lỗi.

Không thực hiện bước Compile.

---

# 9.2. Compile

Compile thực hiện quá trình biên dịch mã nguồn.

## Chức năng

* Gọi hệ thống build đã được Configure.
* Biên dịch các target được chỉ định.
* Thu thập log build.
* Ghi nhận thời gian build.

## Đầu vào

`BuildConfiguration`

## Đầu ra

`BuildArtifacts`

## Điều kiện lỗi

Compile thất bại nếu:

* Compiler trả về lỗi.
* Build Tool trả về Exit Code khác 0.
* Không tạo được binary yêu cầu.

Nếu Compile thất bại:

* Dừng quá trình build.
* Không thực hiện Verify.

---

# 9.3. Verify

Verify kiểm tra kết quả của quá trình build.

## Chức năng

* Kiểm tra BuildArtifacts.
* Kiểm tra binary đã được sinh.
* Kiểm tra Exit Code.
* Kiểm tra các target yêu cầu đã được build thành công.
* Sinh BuildReport.

Verify chỉ kiểm tra kết quả build.

Không thực hiện benchmark.

Không chạy mô hình.

Không kiểm tra hiệu năng.

## Đầu vào

`BuildArtifacts`

## Đầu ra

`BuildReport`

## Điều kiện lỗi

Verify thất bại nếu:

* Thiếu binary bắt buộc.
* Binary không tồn tại.
* BuildArtifacts không hợp lệ.

Nếu Verify thất bại:

* Trả về BuildReport với trạng thái thất bại.
* Không thực hiện lại quá trình build.

---

# 9.4. Clean

Clean chịu trách nhiệm dọn dẹp kết quả build.

## Chức năng

* Xóa Build Directory.
* Xóa log build nếu được yêu cầu.
* Đưa môi trường build về trạng thái sạch.

## Phạm vi

Clean chỉ được phép thao tác trên:

* Build Directory.
* Log Directory.

Clean không được:

* Xóa Source Directory.
* Xóa thư mục `llama.cpp`.
* Xóa mã nguồn của dự án.
* Xóa file cấu hình của người dùng.

Nếu thư mục không tồn tại:

* Clean vẫn được xem là thành công.

---

# 9.5. Retry

Retry là cơ chế thực hiện lại quá trình build khi có yêu cầu từ người dùng hoặc tầng điều phối.

## Chức năng

* Thực hiện lại Configure và Compile với cùng một `BuildConfiguration`.
* Không thay đổi bất kỳ thông tin nào trong cấu hình build.

## Quy tắc

Retry không được:

* Detect lại môi trường.
* Gọi lại Planner.
* Thay đổi Compiler.
* Thay đổi Backend.
* Thay đổi Generator.
* Thay đổi Build Type.

Retry chỉ được thực hiện khi:

* Người dùng yêu cầu.
* Hoặc tầng điều phối quyết định thực hiện lại với cùng một cấu hình.

Nếu cần thay đổi cấu hình build, hệ thống phải bắt đầu lại từ tầng Planner và sinh một `BuildConfiguration` mới.

---

# Quy tắc bắt buộc của tầng Build

* Builder chỉ nhận `BuildConfiguration`.
* Builder không Detect.
* Builder không Planner.
* Builder không thay đổi `BuildConfiguration`.
* Builder không tự động lựa chọn Compiler, Backend hoặc Generator.
* Configure luôn thực hiện trước Compile.
* Compile chỉ thực hiện khi Configure thành công.
* Verify chỉ thực hiện khi Compile thành công.
* Clean chỉ tác động đến thư mục sinh ra trong quá trình build.
* Retry luôn sử dụng nguyên trạng `BuildConfiguration`.
* Mọi lỗi phải được ghi log và phản ánh trong kết quả trả về.
* Builder chỉ chịu trách nhiệm thực thi quá trình build, không đưa ra quyết định hay thay đổi môi trường hệ thống.


# Chương 10. Thực thi lệnh hệ thống

Chương này đặc tả cơ chế thực thi các lệnh hệ thống trong `llama-cpp-builder`.

Mọi lệnh bên ngoài (CMake, Compiler, Build Tool...) đều phải được thực hiện thông qua lớp Wrapper thống nhất.

Không module nào được phép gọi trực tiếp `subprocess` hoặc các API tương đương.

Mục tiêu:

* Chuẩn hóa việc thực thi lệnh.
* Chuẩn hóa xử lý lỗi.
* Chuẩn hóa log.
* Chuẩn hóa quản lý tiến trình.
* Đảm bảo hoạt động nhất quán trên mọi hệ điều hành.

---

# 10.1. Wrapper cho subprocess

Toàn bộ việc thực thi lệnh hệ thống phải đi qua module:

```text
builders/utils/process.py
```

Module này là giao diện duy nhất giữa hệ thống và hệ điều hành.

## Chức năng

Wrapper chịu trách nhiệm:

* Thực thi command.
* Thiết lập thư mục làm việc.
* Thiết lập Environment Variables.
* Thu thập Standard Output.
* Thu thập Standard Error.
* Thu thập Exit Code.
* Quản lý Timeout.
* Hủy tiến trình khi cần.
* Ghi log thực thi.

Các module khác không được phép sử dụng trực tiếp:

* subprocess
* os.system
* os.popen
* shell script

---

## Đầu vào

Wrapper nhận tối thiểu các thông tin sau:

* Command.
* Working Directory.
* Environment Variables.
* Timeout.

---

## Đầu ra

Wrapper trả về:

* Exit Code.
* Standard Output.
* Standard Error.
* Thời gian thực thi.
* Trạng thái thành công hoặc thất bại.

---

## Quy tắc

* Không sử dụng shell nếu không cần thiết.
* Không ghép chuỗi command bằng tay.
* Luôn truyền command dưới dạng danh sách tham số.
* Luôn thu thập stdout và stderr.
* Luôn ghi log command trước khi thực thi.

---

# 10.2. Quản lý Environment Variables

Environment Variables chỉ có hiệu lực trong tiến trình đang thực thi.

Không được thay đổi Environment Variables toàn cục của hệ điều hành.

Builder chỉ được sử dụng các biến môi trường được khai báo trong `BuildConfiguration`.

Ví dụ:

* PATH
* CC
* CXX
* CUDA_HOME
* HIP_PATH

Nếu một biến môi trường đã tồn tại:

* Có thể ghi đè trong phạm vi tiến trình hiện tại.
* Không được thay đổi giá trị của hệ điều hành sau khi chương trình kết thúc.

---

## Quy tắc

* Không ghi Environment Variables vào Registry hoặc cấu hình hệ thống.
* Không sửa file cấu hình của Shell.
* Không tạo Environment Variables vĩnh viễn.

---

# 10.3. Exit Code

Mọi command đều phải được kiểm tra Exit Code.

Quy ước:

```text
0
```

Thực thi thành công.

```text
Khác 0
```

Thực thi thất bại.

Builder không được bỏ qua Exit Code.

Nếu Exit Code khác 0:

* Dừng bước hiện tại.
* Ghi log.
* Trả về lỗi cho tầng gọi.

Không tiếp tục thực hiện các bước phụ thuộc.

---

# 10.4. Timeout

Mỗi command có thể được cấu hình thời gian thực thi tối đa.

Timeout được truyền từ `BuildConfiguration`.

Nếu không chỉ định Timeout:

* Wrapper không áp đặt giới hạn thời gian.

Nếu command vượt quá Timeout:

* Hủy tiến trình.
* Ghi log.
* Trả về lỗi Timeout.

Timeout không được xem là Build thành công.

---

# 10.5. Hủy tiến trình

Wrapper phải hỗ trợ hủy tiến trình khi:

* Người dùng yêu cầu.
* Timeout xảy ra.
* Hệ thống cần dừng quá trình build.

Khi hủy tiến trình:

* Kết thúc tiến trình hiện tại.
* Thu hồi các tài nguyên liên quan nếu có thể.
* Ghi log nguyên nhân hủy.
* Trả về trạng thái thất bại.

Sau khi tiến trình bị hủy:

* Không tiếp tục các bước tiếp theo.
* Không tự động Retry.
* Không thay đổi `BuildConfiguration`.

---

# Quy tắc bắt buộc

* Mọi lệnh hệ thống phải đi qua Wrapper.
* Không module nào được gọi trực tiếp `subprocess`.
* Không sử dụng `os.system`.
* Không sử dụng Shell trừ khi thực sự cần thiết.
* Luôn kiểm tra Exit Code.
* Luôn thu thập stdout và stderr.
* Luôn ghi log trước và sau khi thực thi.
* Environment Variables chỉ có hiệu lực trong tiến trình hiện tại.
* Timeout phải được xử lý thống nhất.
* Việc hủy tiến trình phải an toàn và không làm thay đổi trạng thái của hệ thống ngoài phạm vi Build Directory.

Việc chuẩn hóa cơ chế thực thi lệnh giúp toàn bộ hệ thống hoạt động nhất quán trên nhiều nền tảng, đồng thời giảm rủi ro phát sinh lỗi do khác biệt giữa các hệ điều hành hoặc công cụ build.

# Chương 11. Xử lý lỗi

Chương này quy định cách hệ thống phát hiện, phân loại, xử lý và báo cáo lỗi trong toàn bộ quá trình thực thi.

Mục tiêu của cơ chế xử lý lỗi là:

* Phát hiện lỗi càng sớm càng tốt.
* Không che giấu nguyên nhân lỗi.
* Không tự ý thay đổi yêu cầu của người dùng.
* Đưa ra hướng dẫn khắc phục rõ ràng.
* Đảm bảo trạng thái hệ thống luôn nhất quán sau khi xảy ra lỗi.

Mọi lỗi đều phải được ghi log và phản ánh trong kết quả trả về.

---

# 11.1. Phân loại lỗi

Hệ thống sử dụng ba mức lỗi.

## Fatal

Fatal là lỗi không thể tiếp tục quá trình build.

Đặc điểm:

* Không có khả năng tiếp tục.
* Không có khả năng tự phục hồi.
* Chương trình phải dừng.

Ví dụ:

* Không tìm thấy compiler theo yêu cầu.
* Không tìm thấy CMake.
* Configure thất bại.
* Compile thất bại.
* BuildConfiguration không hợp lệ.
* Source Directory không tồn tại.

Khi gặp Fatal:

* Dừng ngay bước hiện tại.
* Không thực hiện các bước tiếp theo.
* Ghi log.
* Trả về nguyên nhân lỗi.
* Hiển thị Suggestion nếu có.

---

## Recoverable

Recoverable là lỗi hoặc điều kiện bất thường không làm gián đoạn toàn bộ quá trình.

Hệ thống có thể tiếp tục nếu vẫn đảm bảo tính đúng đắn của BuildConfiguration.

Ví dụ:

* Không tìm thấy GPU nhưng vẫn có thể build CPU.
* Không tìm thấy Ninja nhưng đã có Generator khác được lựa chọn.
* Thiếu một thành phần không bắt buộc.

Khi gặp Recoverable:

* Ghi log.
* Tiếp tục thực hiện.
* Thông báo cho người dùng nếu cần.

Recoverable không được làm thay đổi yêu cầu do người dùng chỉ định.

---

## Warning

Warning là thông tin cảnh báo.

Warning không ảnh hưởng đến kết quả build.

Ví dụ:

* Phiên bản compiler cũ hơn phiên bản khuyến nghị.
* Phiên bản CMake cao hơn mức tối thiểu nhưng chưa phải mới nhất.
* Có nhiều compiler khả dụng.

Warning chỉ nhằm cung cấp thêm thông tin.

---

# 11.2. Chính sách Fallback

Fallback chỉ được áp dụng khi:

* Người dùng **không** chỉ định rõ cấu hình.
* Việc thay thế không làm thay đổi mục tiêu build.

Ví dụ:

Nếu người dùng **không** chỉ định Backend:

```text id="v7g0eu"
CUDA

↓

ROCm

↓

Metal

↓

SYCL

↓

Vulkan

↓

CPU
```

Planner được phép lựa chọn Backend phù hợp đầu tiên.

Nếu người dùng **đã chỉ định** Backend:

Ví dụ:

```text id="mxq43d"
--backend cuda
```

nhưng môi trường không hỗ trợ CUDA:

* Không được tự động chuyển sang CPU.
* Không được tự động chuyển sang Backend khác.
* Phải báo lỗi.

Nguyên tắc tương tự áp dụng cho:

* Compiler.
* Generator.
* Build Type.

Fallback không được làm thay đổi yêu cầu của người dùng.

---

# 11.3. Chính sách Suggestion

Suggestion là hướng dẫn giúp người dùng khắc phục lỗi.

Suggestion không thay đổi hành vi của chương trình.

Suggestion nên:

* Ngắn gọn.
* Chính xác.
* Phù hợp với hệ điều hành hiện tại.
* Có thể thực hiện ngay.

Ví dụ:

Không tìm thấy compiler:

```text id="itw5r8"
Ubuntu

sudo apt install build-essential
```

Không tìm thấy CMake:

```text id="9n9d7l"
sudo apt install cmake
```

Không tìm thấy Ninja:

```text id="sc8jho"
sudo apt install ninja-build
```

Suggestion được sinh bởi tầng Detect và được bảo toàn trong toàn bộ quá trình thực thi.

Planner, Builder và Verify không tạo Suggestion mới.

---

# 11.4. Quy tắc dừng chương trình

Chương trình phải dừng ngay khi xảy ra Fatal Error.

Không tiếp tục các bước phía sau.

Ví dụ:

```text id="w5a5m3"
Detect

↓

Planner

↓

Configure thất bại

↓

Dừng
```

Không thực hiện Compile.

Không thực hiện Verify.

---

Nếu Compile thất bại:

```text id="ojszdr"
Compile

↓

Dừng
```

Không thực hiện Verify.

---

Nếu Verify thất bại:

```text id="9zob9u"
Verify

↓

Sinh BuildReport thất bại

↓

Kết thúc
```

---

Chương trình chỉ tiếp tục khi:

* Không có Fatal Error.
* BuildConfiguration hợp lệ.
* Bước trước hoàn thành thành công.

Recoverable và Warning không làm dừng chương trình.

---

# Quy tắc bắt buộc

* Mọi lỗi phải được phân loại thành Fatal, Recoverable hoặc Warning.
* Mọi Fatal Error phải làm dừng quá trình thực thi hiện tại.
* Không che giấu nguyên nhân lỗi.
* Không tự động sửa lỗi bằng cách thay đổi yêu cầu của người dùng.
* Mọi lỗi phải được ghi log.
* Mọi lỗi phải được phản ánh trong kết quả trả về.
* Suggestion chỉ có vai trò hướng dẫn, không được thực hiện tự động.
* Fallback chỉ được phép khi người dùng không chỉ định cấu hình và việc thay thế không làm thay đổi mục tiêu build.
* Sau khi xảy ra Fatal Error, hệ thống phải kết thúc ở trạng thái nhất quán và không để lại các thay đổi ngoài phạm vi Build Directory.


# Chương 12. Logging

Logging là cơ chế ghi nhận toàn bộ quá trình hoạt động của hệ thống nhằm phục vụ việc theo dõi, gỡ lỗi và kiểm tra kết quả build.

Mọi thành phần trong hệ thống đều sử dụng chung một Logger.

Không module nào được tự ghi log theo cách riêng.

Mục tiêu của Logging:

* Ghi lại toàn bộ quá trình build.
* Hỗ trợ phân tích lỗi.
* Hỗ trợ kiểm thử.
* Hỗ trợ tái hiện quá trình build.
* Đảm bảo thông tin log thống nhất trên mọi nền tảng.

---

# 12.1. Mức log

Hệ thống sử dụng bốn mức log.

## DEBUG

Ghi thông tin phục vụ phát triển và gỡ lỗi.

Ví dụ:

* Command được thực thi.
* Environment Variables.
* CMake Options.
* BuildConfiguration.
* Thời gian thực thi của từng bước.

DEBUG chỉ nên sử dụng khi người dùng bật chế độ `verbose`.

---

## INFO

Ghi các thông tin chính của quá trình build.

Ví dụ:

* Bắt đầu Detect.
* Phát hiện Compiler.
* Bắt đầu Configure.
* Bắt đầu Compile.
* Build thành công.

INFO là mức log mặc định.

---

## WARNING

Ghi các cảnh báo không làm dừng chương trình.

Ví dụ:

* Phiên bản Compiler cũ.
* Không có GPU, sử dụng CPU.
* Có nhiều Compiler khả dụng.
* Build Tool không được khuyến nghị.

WARNING không làm thay đổi luồng thực thi.

---

## ERROR

Ghi các lỗi khiến bước hiện tại thất bại.

Ví dụ:

* Configure thất bại.
* Compile thất bại.
* Không tìm thấy Compiler.
* Không tìm thấy CMake.
* Verify thất bại.

ERROR luôn đi kèm nguyên nhân và thông tin hỗ trợ phân tích.

---

# 12.2. Định dạng log

Mỗi bản ghi log phải có cấu trúc thống nhất.

Bao gồm:

* Thời gian.
* Mức log.
* Module.
* Nội dung.

Ví dụ:

```text id="4vjlwm"
2026-07-02 15:20:15 INFO  Detect     Detecting compiler...
2026-07-02 15:20:16 INFO  Planner    Backend selected: CUDA
2026-07-02 15:20:18 ERROR Configure  CMake configure failed.
```

Nếu log liên quan đến command hệ thống thì cần ghi thêm:

* Command.
* Working Directory.
* Exit Code.

Không ghi:

* Mật khẩu.
* Token.
* API Key.
* Thông tin nhạy cảm của người dùng.

---

# 12.3. Vị trí lưu log

Toàn bộ log được lưu trong:

```text id="6zvvwe"
output/logs/
```

Ví dụ:

```text id="x9q1go"
output/

└── logs/

    ├── detect.log

    ├── configure.log

    ├── compile.log

    ├── verify.log

    └── build.log
```

Trong đó:

* `detect.log`: thông tin phát hiện môi trường.
* `configure.log`: quá trình Configure.
* `compile.log`: quá trình Compile.
* `verify.log`: kết quả Verify.
* `build.log`: nhật ký tổng hợp toàn bộ phiên build.

Nếu thư mục chưa tồn tại, Builder được phép tạo tự động.

Log của mỗi lần build phải ghi đè hoặc tạo mới theo chính sách của hệ thống, không được ghi nối không kiểm soát.

---

# 12.4. Hiển thị trên màn hình

Thông tin hiển thị trên màn hình phải ngắn gọn và dễ đọc.

Mục tiêu:

* Cho biết tiến trình hiện tại.
* Thông báo thành công hoặc thất bại.
* Hiển thị Warning và Error quan trọng.

Không hiển thị:

* Stack Trace.
* Command đầy đủ.
* Environment Variables.
* Nội dung log chi tiết.

Thông tin chi tiết được lưu trong các tệp log.

Ví dụ:

```text id="b8q4j4"
========== Detect ==========
✓ System
✓ Compiler
✓ CMake
✓ Generator
✓ GPU

========== Planner ==========
✓ Backend: CUDA
✓ Compiler: GCC

========== Build ==========
✓ Configure
✓ Compile

========== Verify ==========
✓ llama-cli
✓ llama-server

Build completed successfully.
```

Nếu xảy ra lỗi:

```text id="zk2ggr"
========== Build ==========
✗ Configure failed

Reason:
CMake was not found.

Suggestion:
sudo apt install cmake

See:
output/logs/configure.log
```

Màn hình chỉ hiển thị thông tin cần thiết để người dùng biết trạng thái hiện tại và cách xử lý.

---

# Quy tắc bắt buộc

* Toàn bộ hệ thống chỉ sử dụng một cơ chế Logging thống nhất.
* Mọi module phải ghi log thông qua Logger dùng chung.
* Không ghi trực tiếp ra file từ các module nghiệp vụ.
* Mọi lỗi phải được ghi vào log trước khi trả về cho tầng gọi.
* Không ghi thông tin nhạy cảm vào log.
* Thông tin hiển thị trên màn hình phải là bản tóm tắt của log, không thay thế log.
* Log phải đủ chi tiết để tái hiện và phân tích toàn bộ quá trình build.
* Việc tắt hoặc giảm mức log không được làm thay đổi hành vi của hệ thống.


# Chương 13. Giao diện dòng lệnh (CLI)

CLI là giao diện duy nhất giữa người dùng và hệ thống.

Mọi thao tác của người dùng đều phải đi qua CLI.

CLI không chứa business logic. Nhiệm vụ của CLI chỉ là:

* Phân tích tham số.
* Kiểm tra tính hợp lệ của tham số.
* Sinh `BuildRequest`.
* Gọi tầng Detect.
* Hiển thị kết quả cuối cùng.

---

# 13.1. Cú pháp chung

Chương trình được thực thi thông qua:

```bash
python build.py [OPTIONS]
```

hoặc

```bash
python build.py <COMMAND> [OPTIONS]
```

CLI hỗ trợ các nhóm lệnh sau:

* build
* clean
* detect
* verify
* version
* help

Nếu không truyền Command:

```bash
python build.py
```

CLI mặc định thực hiện:

```text
build
```

---

# 13.2. Các tùy chọn

## Build

| Tham số        | Ý nghĩa                                      |
| -------------- | -------------------------------------------- |
| `--backend`    | Chỉ định Backend                             |
| `--compiler`   | Chỉ định Compiler                            |
| `--generator`  | Chỉ định Build Generator                     |
| `--build-type` | Chỉ định Build Type                          |
| `--source`     | Thư mục mã nguồn `llama.cpp`                 |
| `--build-dir`  | Thư mục build                                |
| `--jobs`       | Số luồng biên dịch                           |
| `--target`     | Target cần build (có thể chỉ định nhiều lần) |
| `--clean`      | Xóa thư mục build trước khi build            |
| `--verbose`    | Hiển thị DEBUG Log                           |

---

## Detect

```bash
python build.py detect
```

Thực hiện Detect môi trường.

Không Build.

Không Configure.

Không Compile.

---

## Clean

```bash
python build.py clean
```

Xóa Build Directory.

Không xóa Source Directory.

---

## Verify

```bash
python build.py verify
```

Kiểm tra kết quả build.

Không Build lại.

---

## Version

```bash
python build.py version
```

Hiển thị phiên bản của chương trình.

---

## Help

```bash
python build.py --help
```

Hiển thị hướng dẫn sử dụng.

---

# 13.3. Ví dụ sử dụng

## Build mặc định

```bash
python build.py
```

---

## Chỉ Detect môi trường

```bash
python build.py detect
```

---

## Build với Backend CUDA

```bash
python build.py \
    --backend cuda
```

---

## Build với Compiler GCC

```bash
python build.py \
    --compiler gcc
```

---

## Build với Ninja

```bash
python build.py \
    --generator ninja
```

---

## Build Release

```bash
python build.py \
    --build-type Release
```

---

## Build Debug

```bash
python build.py \
    --build-type Debug
```

---

## Build với nhiều luồng

```bash
python build.py \
    --jobs 16
```

---

## Build một Target

```bash
python build.py \
    --target llama-cli
```

---

## Build nhiều Target

```bash
python build.py \
    --target llama-cli \
    --target llama-server
```

---

## Clean Build

```bash
python build.py \
    --clean
```

---

## Build với Log chi tiết

```bash
python build.py \
    --verbose
```

---

## Chỉ định Source Directory

```bash
python build.py \
    --source ./llama.cpp
```

---

## Chỉ định Build Directory

```bash
python build.py \
    --build-dir ./output/build
```

---

# 13.4. Quy tắc ưu tiên tham số

Planner sử dụng các giá trị theo thứ tự ưu tiên sau.

```text
Tham số CLI

↓

Giá trị mặc định của hệ thống

↓

Tự động lựa chọn dựa trên Detect
```

Nguyên tắc:

* Nếu người dùng chỉ định tham số hợp lệ, hệ thống phải sử dụng đúng giá trị đó.
* Nếu người dùng chỉ định tham số không hợp lệ hoặc môi trường không hỗ trợ, Planner phải dừng và báo lỗi.
* Hệ thống không được tự động thay thế lựa chọn của người dùng bằng giá trị khác.
* Nếu người dùng không chỉ định tham số, Planner được phép lựa chọn giá trị phù hợp dựa trên `BuildEnvironment`.

Ví dụ:

Người dùng chỉ định:

```bash
python build.py --backend cuda
```

Nhưng hệ thống không hỗ trợ CUDA.

Kết quả:

* Báo lỗi.
* Hiển thị Suggestion nếu có.
* Không tự động chuyển sang CPU.

Người dùng không chỉ định Backend.

Kết quả:

Planner lựa chọn Backend phù hợp theo chính sách đã định nghĩa trong Chương 8.

---

# Quy tắc bắt buộc

* CLI là điểm vào duy nhất của hệ thống.
* CLI không chứa business logic.
* CLI chỉ sinh `BuildRequest`.
* CLI không Detect.
* CLI không Planner.
* CLI không Build.
* Mọi tham số phải được kiểm tra tính hợp lệ trước khi tạo `BuildRequest`.
* Mọi lỗi phân tích tham số phải được phát hiện trước khi chuyển sang tầng Detect.
* Cú pháp và tên tham số phải thống nhất trên mọi hệ điều hành.
* Các tham số của CLI phải ổn định, tương thích ngược và không thay đổi nếu không có lý do đặc biệt.


# Chương 14. Cấu hình

Hệ thống hỗ trợ cấu hình thông qua tệp cấu hình nhằm giảm số lượng tham số dòng lệnh và cho phép tái sử dụng các thiết lập build.

Mọi cấu hình đều được chuyển thành `BuildRequest` trước khi chuyển sang tầng Detect.

File cấu hình chỉ cung cấp giá trị mặc định, không thay đổi kiến trúc hay luồng hoạt động của hệ thống.

---

# 14.1. Cấu trúc file cấu hình

Hệ thống sử dụng một tệp cấu hình duy nhất.

Tên mặc định:

```text id="u9z7k1"
builder.yaml
```

Vị trí mặc định:

```text id="y6a3dm"
llama-cpp-builder/

└── builder.yaml
```

Nếu người dùng muốn sử dụng tệp khác:

```bash id="b0l41r"
python build.py --config path/to/builder.yaml
```

---

## Nội dung cấu hình

File cấu hình có thể định nghĩa các giá trị sau:

* compiler
* backend
* generator
* build_type
* source_directory
* build_directory
* install_directory
* jobs
* targets
* clean
* verbose

Ví dụ:

```yaml id="vqczhz"
compiler: gcc

backend: cuda

generator: ninja

build_type: Release

source_directory: ./llama.cpp

build_directory: ./output/build

jobs: 16

targets:
  - llama-cli
  - llama-server

clean: false

verbose: false
```

Mọi trường đều là tùy chọn.

Các trường không được khai báo sẽ được xác định theo quy tắc mặc định.

Nếu file cấu hình chứa trường không được hỗ trợ:

* Bỏ qua trường đó.
* Ghi Warning vào log.

Không dừng chương trình.

---

# 14.2. Giá trị mặc định

Nếu người dùng không chỉ định trong CLI hoặc Config, hệ thống sử dụng giá trị mặc định.

| Thuộc tính      | Giá trị mặc định                        |
| --------------- | --------------------------------------- |
| Build Type      | Release                                 |
| Build Directory | output/build                            |
| Jobs            | Số luồng CPU của hệ thống               |
| Clean           | false                                   |
| Verbose         | false                                   |
| Targets         | Toàn bộ target mặc định của `llama.cpp` |

Các thuộc tính sau không có giá trị mặc định cố định:

* Compiler
* Backend
* Generator

Các giá trị này được Planner lựa chọn dựa trên `BuildEnvironment`.

---

# 14.3. Thứ tự ưu tiên

Mỗi thuộc tính trong `BuildRequest` được xác định theo thứ tự ưu tiên sau:

```text id="p6g0oc"
CLI

↓

Config

↓

Auto Detect
```

Ý nghĩa:

### CLI

Nếu người dùng chỉ định bằng tham số dòng lệnh:

```bash id="4d9dru"
python build.py --backend cuda
```

Giá trị này luôn được ưu tiên cao nhất.

Planner phải sử dụng đúng giá trị nếu hợp lệ.

Nếu không hợp lệ:

* Báo lỗi.
* Không tự động thay thế.

---

### Config

Nếu CLI không chỉ định:

Planner sử dụng giá trị trong:

```text id="7m8gcn"
builder.yaml
```

Nếu giá trị trong Config không hợp lệ:

* Báo lỗi.
* Không tự động thay thế.

---

### Auto Detect

Nếu cả CLI và Config đều không chỉ định:

Planner lựa chọn dựa trên:

```text id="yzjxof"
BuildEnvironment
```

Ví dụ:

* Compiler mặc định.
* Generator mặc định.
* Backend phù hợp nhất.

Auto Detect chỉ áp dụng cho các thuộc tính có thể tự xác định.

---

# Quy tắc bắt buộc

* Mỗi phiên build chỉ sử dụng một tệp cấu hình.
* File cấu hình chỉ cung cấp giá trị mặc định.
* CLI luôn có độ ưu tiên cao hơn Config.
* Config luôn có độ ưu tiên cao hơn Auto Detect.
* Planner không được thay đổi giá trị do CLI hoặc Config chỉ định.
* Mọi giá trị cấu hình phải được kiểm tra trước khi tạo `BuildConfiguration`.
* File cấu hình không được chứa logic, biểu thức hoặc mã thực thi.
* Mọi giá trị cấu hình đều phải có kiểu dữ liệu xác định và ánh xạ trực tiếp tới các trường của `BuildRequest`.
* Việc không có file cấu hình không được xem là lỗi; hệ thống vẫn phải hoạt động bình thường dựa trên tham số CLI và cơ chế Auto Detect.
---

# Chương 15. Hướng dẫn mở rộng

## 15.1. Thêm Compiler

## 15.2. Thêm Backend

## 15.3. Thêm Generator

## 15.4. Thêm Detector

## 15.5. Thêm Planner

## 15.6. Thêm Builder

---

# Chương 16. Quy ước phát triển

## 16.1. Quy tắc đặt tên

## 16.2. Quy tắc import

## 16.3. Quy tắc viết API

## 16.4. Quy tắc xử lý Exception

## 16.5. Quy tắc viết Logging

## 16.6. Quy tắc Review Code

---

# Chương 17. Chiến lược kiểm thử

## 17.1. Unit Test

## 17.2. Integration Test

## 17.3. Cross-platform Test

## 17.4. Regression Test

---

# Chương 18. Các ràng buộc thiết kế

* Không sửa mã nguồn `llama.cpp`.
* Không thêm file vào `llama.cpp`.
* Không patch upstream.
* Chỉ build thông qua CMake.
* Toàn bộ output nằm ngoài thư mục `llama.cpp`.
* Detect không được build.
* Planner không được detect.
* Builder không được tự quyết định cấu hình build.

---

# Chương 19. Phụ lục

## 19.1. Danh sách Compiler

## 19.2. Danh sách Backend

## 19.3. Danh sách Generator

## 19.4. Danh sách thuật ngữ

## 19.5. Tài liệu tham khảo
