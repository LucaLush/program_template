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
cmake_preset_type = "{{ cookiecutter.cmake_preset_type }}"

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

configurations = (
    ("debug", "Debug"),
    ("relwithdebinfo", "RelWithDebInfo"),
    ("release", "Release"),
)
is_multi_config = cmake_preset_type.startswith("Multi-Config")
if is_multi_config:
    presets["configurePresets"] = [
        {
            "name": "default",
            "displayName": "Default Multi-Config (Ninja)",
            "description": "Configure once to build all configurations",
            "generator": "Ninja Multi-Config",
            "binaryDir": "${sourceDir}/build",
            "cacheVariables": {"CMAKE_EXPORT_COMPILE_COMMANDS": "ON"},
        }
    ]
    presets["buildPresets"] = [
        {
            "name": name,
            "displayName": f"Build {configuration}",
            "configurePreset": "default",
            "configuration": configuration,
        }
        for name, configuration in configurations
    ]
else:
    generator = (
        "Ninja"
        if cmake_preset_type == "Single-Config (Ninja)"
        else "Unix Makefiles"
    )
    presets["configurePresets"] = [
        {
            "name": name,
            "displayName": f"Configure {configuration} ({generator})",
            "generator": generator,
            "binaryDir": "$" + "{sourceDir}/build/" + name,
            "cacheVariables": {
                "CMAKE_BUILD_TYPE": configuration,
                "CMAKE_EXPORT_COMPILE_COMMANDS": "ON",
            },
        }
        for name, configuration in configurations
    ]
    presets["buildPresets"] = [
        {
            "name": name,
            "displayName": f"Build {configuration}",
            "configurePreset": name,
        }
        for name, configuration in configurations
    ]

if use_vcpkg == "yes":
    for configure_preset in presets["configurePresets"]:
        configure_preset["cacheVariables"]["CMAKE_TOOLCHAIN_FILE"] = (
            "$env{VCPKG_ROOT}/scripts/buildsystems/vcpkg.cmake"
        )
if add_testing == "yes":
    presets["testPresets"] = [
        {
            "name": name,
            "displayName": f"Test {configuration}",
            "configurePreset": "default" if is_multi_config else name,
            "output": {"outputOnFailure": True},
            **({"configuration": configuration} if is_multi_config else {}),
        }
        for name, configuration in configurations
    ]
else:
    presets.pop("testPresets", None)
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
