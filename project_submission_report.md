# Project Synopsis & Report: Fortran Array Bounds Checker

## Overview
This project introduces a comprehensive compile-time array bounds checker to the LLVM Flang compiler. By hooking into the semantic analysis phase with a custom AST visitor, the compiler can now proactively detect and report out-of-bounds array accesses, invalid slices, and memory allocation issues before execution. Additionally, a web-based UI playground was built to demonstrate and test these features interactively.

## Key Features
1. **Constant Bounds Checking**: Detects out-of-bound static array indexing.
2. **Custom Lower Bounds**: Supports arrays with negative or custom lower bounds (e.g., `A(-5:5)`).
3. **Multi-dimensional Support**: Independently verifies access bounds for each dimension.
4. **Array Slices**: Validates slice triplet boundaries (e.g., `A(1:10:2)`).
5. **Allocatable Tracking**: Tracks dynamically allocated memory bounds via `ALLOCATE` statements.
6. **Subroutine Arguments**: Warns when undersized arrays are passed to dummy arguments.
7. **Common Blocks**: Enforces strict boundaries within common blocks to prevent variable overflows.
8. **Interactive UI**: A Python-based server and frontend to write code and immediately see compiler bounds errors.

## Project Structure & Changes
* **Core Logic**:
  * `flang/include/flang/Semantics/check-array-bounds.h` (Interface & `ArrayBoundsChecker` class definition)
  * `flang/lib/Semantics/check-array-bounds.cpp` (Core logic for checking bounds, slices, and tracking memory)
* **Compiler Integration**:
  * `flang/lib/Semantics/semantics.cpp` (Injects the new checker into the Flang semantic pipeline)
  * `flang/lib/Semantics/CMakeLists.txt` (Adds the new checker to the build system)
* **Testing**:
  * `flang/test/Semantics/array-bounds/test*.f90` (11 regression tests to verify edge cases)
* **Web UI**:
  * `bounds_checker_ui/playground_server.py` & `index.html` (Local development server and user interface)

## How to Run

**1. Command Line Interface (Tests):**
```bash
export FLANG=~/llvm-project/build/bin/flang-23
$FLANG -fc1 -fsyntax-only ~/llvm-project/flang/test/Semantics/array-bounds/test1_*.f90
```

**2. Interactive Web UI:**
```bash
cd ~/llvm-project/bounds_checker_ui
python3 playground_server.py
```
*Then navigate to `http://localhost:8000` in your web browser.*
