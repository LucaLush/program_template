import json
import os
import shutil

def remove_file(filepath):
    if os.path.exists(filepath):
        os.remove(filepath)

def remove_dir(dirpath):
    if os.path.exists(dirpath):
        shutil.rmtree(dirpath)

# Retrieve Cookiecutter variables
project_type = "{{ cookiecutter.project_type }}"
use_vcpkg = "{{ cookiecutter.use_vcpkg }}"
use_doxygen = "{{ cookiecutter.use_doxygen }}"
add_testing = "{{ cookiecutter.add_testing }}"
add_benchmark = "{{ cookiecutter.add_benchmark }}"
cmake_minimum_version = "{{ cookiecutter.cmake_minimum_version }}"

# Keep the preset's minimum version in sync with CMakeLists.txt.
version_parts = cmake_minimum_version.split(".")
if not 2 <= len(version_parts) <= 3 or not all(part.isdigit() for part in version_parts):
    raise ValueError("cmake_minimum_version must be in major.minor[.patch] format")
version_parts = [int(part) for part in version_parts]
version_parts += [0] * (3 - len(version_parts))

with open("CMakePresets.json", "r", encoding="utf-8") as presets_file:
    presets = json.load(presets_file)

presets["cmakeMinimumRequired"] = dict(
    zip(("major", "minor", "patch"), version_parts)
)
if use_vcpkg == "yes":
    presets["configurePresets"][0]["cacheVariables"]["CMAKE_TOOLCHAIN_FILE"] = (
        "$env{VCPKG_ROOT}/scripts/buildsystems/vcpkg.cmake"
    )
if add_testing == "yes":
    presets["testPresets"] = [
        {
            "name": name,
            "displayName": f"Test {configuration}",
            "configurePreset": "default",
            "configuration": configuration,
            "output": {"outputOnFailure": True},
        }
        for name, configuration in (
            ("debug", "Debug"),
            ("relwithdebinfo", "RelWithDebInfo"),
            ("release", "Release"),
        )
    ]
with open("CMakePresets.json", "w", encoding="utf-8") as presets_file:
    json.dump(presets, presets_file, indent=2)
    presets_file.write("\n")

# Cleanup vcpkg
if use_vcpkg == "no":
    remove_file("vcpkg.json")

# Cleanup doxygen
if use_doxygen == "no":
    remove_dir("docs")

# Cleanup testing
if add_testing == "no":
    remove_dir("tests")

# Cleanup benchmark
if add_benchmark == "no":
    remove_dir("benchmarks")

# Cleanup source code structure depending on project type
if project_type == "Executable":
    remove_dir("include")
    remove_file(os.path.join("src", "lib.cpp"))
elif project_type == "Library":
    remove_file(os.path.join("src", "main.cpp"))
