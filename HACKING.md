# Hacking

Developer notes for working on `pynanospect`.

If you plan to contribute, read [CONTRIBUTING.md](CONTRIBUTING.md).

## Developer mode

Build system targets that are only useful for developers of this project are
hidden if the `pynanospect_DEVELOPER_MODE` option is disabled. Enabling this
option makes tests and other developer targets available.

Developer mode is enabled by the checked-in Windows presets and in CI.

## Presets

This repository already includes a `CMakeUserPresets.json` tailored for local
Windows development. Use that as the default entry point unless you have a
specific reason to create your own user-local overrides.

> **Note**
> Visual Studio may try to configure the project automatically when it opens.
> If that gets in the way, set `Tools > Options > CMake > Never run configure
> step automatically` before opening the repository.

## Dependency manager

The presets use [vcpkg](https://github.com/microsoft/vcpkg). Ensure either
`VCPKG_ROOT` is set or pass `-DCMAKE_TOOLCHAIN_FILE=...` when configuring, as
described in [BUILDING.md](BUILDING.md).

## Configure, build, and test

From the project root:

```powershell
cmake --preset=dev
cmake --build --preset=dev
ctest --preset=dev
```

## Developer mode targets

These are targets you may invoke with `cmake --build --preset dev -t <target>`:

### `format-check` and `format-fix`

These targets run `clang-format` across the source tree to check or fix
formatting. Customize them with the `FORMAT_PATTERNS` and `FORMAT_COMMAND`
cache variables when needed.
