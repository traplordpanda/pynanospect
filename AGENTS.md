## 1. Development Environment
All code must be compatible with the following environment:
* **Host:** Windows 10/11 (x64)
* **Compiler:** MSVC (latest) with `/std:c++latest` (C++23)
* **Build System:** CMake + `vcpkg`
* **Dependency Management:** `vcpkg` integrated via toolchain file.

### Build Command
The following command can be used to compile code using the CMakeLists.txt file:
```powershell
cmake -S . -B build --preset dev-win64 -DCMAKE_TOOLCHAIN_FILE="C:\Users\kyle\code\vcpkg\scripts\buildsystems\vcpkg.cmake"
```

## 2. Modern C++ Style Guide (C++23 Standard)
We do not write "C with Classes." We write Modern, expressive C++. 

### "Auto Everywhere" (AAA) Policy
Use `auto` for all variable declarations and function return types. 
* **Rule:** Always use trailing return types for functions.
* **Example:**
  ```cpp
  auto get_base_address(std::string_view module_name) -> std::expected<uintptr_t, ErrorCode>;
  ```

### Explicit Object Parameters ("Deducing this")
When defining member functions, especially within templates or when handling const-correctness, prefer C++23 explicit object parameters.
* **Example:**
  ```cpp
  auto get_value(this auto&& self) -> int {
      return self.m_internal_value;
  }
  ```

### Compile-Time First
* Use `constexpr` for any computation that can be resolved at compile time.
* Use `consteval` for functions that *must* be evaluated at compile time.
* Use `if constexpr` to validate assumptions about memory offsets or sizes.

### Memory & Safety
* **Zero Raw Pointers:** Use `std::unique_ptr` or `std::shared_ptr` for ownership. Use `std::span` or `std::string_view` for observation.
* **RAII for Windows Handles:** Wrap `HANDLE` and other Windows-specific resources in RAII classes to ensure they close on destruction.
* **No `printf`:** Use `std::print` or `std::format` or the `fmt` library (C++23).

## 3. Communication Patterns
* **Code Reviews:** Agents must flag any use of legacy C-style casts; use `static_cast`, `reinterpret_cast`, or `bit_cast`.

