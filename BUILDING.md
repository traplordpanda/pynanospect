# Building with CMake

## Dependencies

For the C++ dependencies, refer to [vcpkg.json](vcpkg.json).

## Build

This project is Windows-only and is intended to be built with MSVC, CMake
presets, and `vcpkg`.

Configure with the checked-in development preset:

```powershell
cmake --preset dev-win64 -DCMAKE_TOOLCHAIN_FILE="C:\Users\kyle\code\vcpkg\scripts\buildsystems\vcpkg.cmake"
```

Build the default debug configuration:

```powershell
cmake --build --preset dev
```

Run tests from the same preset:

```powershell
ctest --preset dev
```

## Install

After building, install the release artifacts with:

```powershell
cmake --install build --config Release
```
