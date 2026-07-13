# Fortran Array Bounds Checker Implementation Report

This document outlines the modifications made to the LLVM Flang compiler to introduce compile-time array bounds checking. It details what features were added, which files were changed, and why each change was necessary. This report is structured to help you easily explain your work.

## 1. Overview of Changes in the Compiler

You introduced a new semantic checker to the Flang compiler's analysis phase. Previously, Flang did not perform comprehensive compile-time checks on array access boundaries. You built an AST (Abstract Syntax Tree) visitor that hooks directly into the compiler's semantic phase to inspect array declarations, function calls, `ALLOCATE` statements, and array accesses (including slices and subscripts). If an array is accessed out of bounds, your code instructs the compiler to emit a customized semantic error or warning before the code ever reaches execution.

## 2. Features Implemented

Here is a list of features your bounds checker supports, one by one:

1. **Basic Constant Bounds Checking:** Analyzes declarations with constant bounds (e.g., `REAL :: A(1:10)`) and throws errors if indexed with constants outside this range (like `A(11)` or `A(0)`).
2. **Negative and Custom Lower Bounds:** Fully handles arrays declared with custom lower bounds (e.g., `INTEGER :: arr(-5:5)`) and correctly checks indices against both the custom lower and upper boundaries.
3. **Multi-dimensional Arrays:** Supports multi-dimensional arrays (e.g., `GRID(3, 4)`). It independently verifies the access bounds for each specific dimension (e.g., `GRID(4, 1)` fails on the row bound, `GRID(1, 5)` fails on the column bound).
4. **Array Slices (Subscript Triplets):** Validates array slice syntax (e.g., `A(-1:12)` or `A(1:11:2)`). It checks if the slice's lower or upper boundaries exceed the declared array boundaries.
5. **Allocatable Tracking:** Tracks dynamic memory allocations via the `ALLOCATE` statement. When an array is dynamically allocated (e.g., `ALLOCATE(A(10))`), it records those bounds and verifies subsequent accesses.
6. **Function/Subroutine Argument Size Checking:** Detects when an array passed to a function or subroutine is smaller than the expected dummy argument size (e.g., passing an array of size 3 to a parameter expecting size 10) and emits a warning about a known-bad interface.
7. **Common Blocks Validation:** Accurately tracks arrays declared together inside common blocks (e.g., `REAL :: A(10), B(5), C(20)`) and enforces their respective individual bounds, avoiding overflows into neighboring common block variables.
8. **Summary Statistics Reporting:** Outputs a clear console summary at the end of compilation, detailing the number of verified safe accesses, errors, warnings, tracked allocatables, and common block arrays.

## 3. Exact File Changes and Why They Are Required

Below is a breakdown of every file modified or created, its exact path, and its purpose in your implementation:

### 1. The Header File (Interface)
**Path:** `flang/include/flang/Semantics/check-array-bounds.h`
* **What was changed:** A new header file was created. It defines the `ArrayBoundsChecker` class (which inherits from the compiler's `BaseChecker`), data structures (`DimBounds`, `BoundsCheckStats`), and maps for tracking array states.
* **Why it is required:** This establishes the interface for the checker. It declares the hooks into the AST (`Enter(const parser::ArrayElement &)`, `Enter(const parser::EntityDecl &)`, etc.) so that the compiler's visitor pattern knows this checker exists and what nodes it cares about.

### 2. The Source File (Core Logic)
**Path:** `flang/lib/Semantics/check-array-bounds.cpp`
* **What was changed:** A new C++ source file was created containing the entire implementation of the `ArrayBoundsChecker`.
* **Why it is required:** This is the "brain" of your feature. It contains the logic to parse triplet bounds, track memory allocations, compare subscript indices against stored bounds maps, and format the error messages and hints emitted to the user.

### 3. CMake Build System
**Path:** `flang/lib/Semantics/CMakeLists.txt`
* **What was changed:** Appended `check-array-bounds.cpp` to the list of source files built by this directory.
* **Why it is required:** LLVM uses CMake. Without adding your new `.cpp` file here, the build system would ignore it, and your checker wouldn't be compiled into the `libFortranSemantics.a` library.

### 4. Semantics Pipeline Integration
**Path:** `flang/lib/Semantics/semantics.cpp`
* **What was changed:** Added `#include "flang/Semantics/check-array-bounds.h"` and added `ArrayBoundsChecker` to the tuple of semantic checkers (around line 243).
* **Why it is required:** Flang executes a specific list of semantic checks over the parsed syntax tree. By injecting your checker into this file, you instruct the compiler to actively execute your bounds checking rules during the semantic analysis phase.

### 5. Regression Test Suite
**Path:** `flang/test/Semantics/array-bounds/test*.f90`
* **What was changed:** 11 distinct Fortran test files were added to this directory.
* **Why it is required:** In compiler engineering, testing is paramount. These files verify that all your edge cases (multi-dimensional, allocatable, slice bounds, etc.) throw the exact errors expected, ensuring future compiler updates don't break your logic.

how to run the project on cli
Set the compiler path first
FLANG=~/llvm-project/build/bin/flang-23

Run all 11 tests at once
for i in 1 2 3 4 5 6 7 8 9 10 11; do
  echo "========================================="
  echo "TEST $i"
  echo "========================================="
  $FLANG -fc1 -fsyntax-only \
    ~/llvm-project/flang/test/Semantics/array-bounds/test${i}_*.f90 2>&1
  echo ""
done


to run frontend

cd ~/llvm-project/bounds_checker_ui
python3 playground_server.py

if any error in frontend running then kill the port using 
fuser -k 8000/tcp
