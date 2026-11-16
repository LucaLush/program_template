# {{ cookiecutter.project_name }}

A modern C++ {{ cookiecutter.project_type.lower() }} project.

## Requirements

* CMake >= {{ cookiecutter.cmake_minimum_version }} (CMakePresets.json requires >= 3.20)
{% if cookiecutter.cmake_preset_type == "Single-Config (Unix Makefiles)" -%}
* GNU Make (the presets use the `Unix Makefiles` generator)
{% else -%}
* [Ninja](https://ninja-build.org/) (the presets use a Ninja generator)
{% endif -%}
* C++ compiler supporting C++{{ cookiecutter.cpp_standard }}
{%- if cookiecutter.use_vcpkg == "yes" %}
* vcpkg package manager (ensure the `VCPKG_ROOT` environment variable is set)
{%- endif %}
{% if cookiecutter.add_testing == "yes" and cookiecutter.use_vcpkg == "no" -%}
* Internet access on the first CMake configure to download GoogleTest with FetchContent
{% endif -%}
{%- if cookiecutter.use_doxygen == "yes" %}
* Doxygen (optional, for documentation generation)
{%- endif %}

## Building the Project

### Using CMake Presets (Recommended)

{% if cookiecutter.cmake_preset_type == "Multi-Config (Ninja Multi-Config)" -%}
The presets use `Ninja Multi-Config`: configure once into `build/`, then build any configuration.
`compile_commands.json` is exported to `build/`.

1. Configure the project (only needed once):
   ```bash
   cmake --preset default
   ```
2. Build the desired configuration:
   ```bash
   cmake --build --preset debug           # Debug
   cmake --build --preset relwithdebinfo  # RelWithDebInfo
   cmake --build --preset release         # Release
   ```
{% if cookiecutter.add_testing == "yes" -%}
3. Run tests for a built configuration:
   ```bash
   ctest --preset debug
   ```
{% endif -%}
{% else -%}
The presets use a single-configuration generator. Configure each build type separately; each gets its own build directory.

1. Configure and build the desired configuration:
   ```bash
   cmake --preset debug
   cmake --build --preset debug
   ```
   Use `relwithdebinfo` or `release` instead of `debug` for the other configurations.
   `compile_commands.json` is exported to each configuration's build directory.
{% if cookiecutter.add_testing == "yes" -%}
2. Run tests for the configured build:
   ```bash
   ctest --preset debug
   ```
{% endif -%}
{% endif %}

### Traditional CMake

{% if cookiecutter.cmake_preset_type == "Multi-Config (Ninja Multi-Config)" -%}
1. Configure with the multi-config generator:
   ```bash
   cmake -B build -S . -G "Ninja Multi-Config" {% if cookiecutter.use_vcpkg == "yes" %}-DCMAKE_TOOLCHAIN_FILE=$VCPKG_ROOT/scripts/buildsystems/vcpkg.cmake{% endif %}
   ```
2. Build a configuration:
   ```bash
   cmake --build build --config Debug
   ```
{% if cookiecutter.add_testing == "yes" -%}
3. Run tests:
   ```bash
   ctest --test-dir build -C Debug
   ```
{% endif -%}
{% else -%}
1. Configure a build type (example uses Debug):
   ```bash
   cmake -B build/debug -S . -G "{% if cookiecutter.cmake_preset_type == 'Single-Config (Ninja)' %}Ninja{% else %}Unix Makefiles{% endif %}" -DCMAKE_BUILD_TYPE=Debug {% if cookiecutter.use_vcpkg == "yes" %}-DCMAKE_TOOLCHAIN_FILE=$VCPKG_ROOT/scripts/buildsystems/vcpkg.cmake{% endif %}
   ```
2. Build:
   ```bash
   cmake --build build/debug
   ```
{% if cookiecutter.add_testing == "yes" -%}
3. Run tests:
   ```bash
   ctest --test-dir build/debug
   ```
{% endif -%}
{% endif %}

{%- if cookiecutter.add_benchmark == "yes" %}
## Running Benchmarks

Benchmarks measure code performance using Google Benchmark. **Run benchmarks in Release mode** for accurate results:

### Using CMake Presets
```bash
# Build benchmark with the release preset
cmake --build --preset release --target benchmarks

# Execute benchmark binary
{% if cookiecutter.cmake_preset_type == "Multi-Config (Ninja Multi-Config)" -%}
./build/benchmarks/Release/benchmarks
{% else -%}
./build/release/benchmarks/benchmarks
{% endif %}
```

### Traditional CMake
```bash
{% if cookiecutter.cmake_preset_type == "Multi-Config (Ninja Multi-Config)" -%}
cmake -B build -S . -G "Ninja Multi-Config" {% if cookiecutter.use_vcpkg == "yes" %}-DCMAKE_TOOLCHAIN_FILE=$VCPKG_ROOT/scripts/buildsystems/vcpkg.cmake{% endif %}
cmake --build build --config Release --target benchmarks
./build/benchmarks/Release/benchmarks
{% else -%}
cmake -B build/release -S . -G "{% if cookiecutter.cmake_preset_type == 'Single-Config (Ninja)' %}Ninja{% else %}Unix Makefiles{% endif %}" -DCMAKE_BUILD_TYPE=Release {% if cookiecutter.use_vcpkg == "yes" %}-DCMAKE_TOOLCHAIN_FILE=$VCPKG_ROOT/scripts/buildsystems/vcpkg.cmake{% endif %}
cmake --build build/release --target benchmarks
./build/release/benchmarks/benchmarks
{% endif %}
```
{%- endif %}

{%- if cookiecutter.use_doxygen == "yes" %}
## Generating Documentation

To build documentation, run the following target:
```bash
cmake --build --preset debug --target doc
```
The HTML documentation will be generated in `docs/html/index.html`.
{%- endif %}

## Installation

To install the project files to a system or specific directory:

```bash
# Build the project first
cmake --build --preset release

# Install the Release configuration to a custom prefix directory
{% if cookiecutter.cmake_preset_type == "Multi-Config (Ninja Multi-Config)" -%}
cmake --install build --config Release --prefix /path/to/install/directory
{% else -%}
cmake --install build/release --prefix /path/to/install/directory
{% endif %}
```

{% if cookiecutter.project_type == "Library" -%}
### Consuming the Library in Downstream Projects

Once installed, downstream C++ CMake projects can easily find and link to this library:

```cmake
# In the downstream project's CMakeLists.txt
find_package({{ cookiecutter.project_name }} REQUIRED)

add_executable(my_app main.cpp)
target_link_libraries(my_app PRIVATE {{ cookiecutter.project_name }}::{{ cookiecutter.project_name }})
```
Ensure you add the library's installation prefix to the downstream project's `CMAKE_PREFIX_PATH` if it was installed to a non-standard location:
```bash
cmake -B build -S . -DCMAKE_PREFIX_PATH=/path/to/install/directory
```
{%- endif %}
