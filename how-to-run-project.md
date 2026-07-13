##how to run the project on cli
##Set the compiler path first

FLANG=~/llvm-project/build/bin/flang-23

##Run all 11 tests at once

for i in 1 2 3 4 5 6 7 8 9 10 11; do
  echo "========================================="
  echo "TEST $i"
  echo "========================================="
  $FLANG -fc1 -fsyntax-only \
    ~/llvm-project/flang/test/Semantics/array-bounds/test${i}_*.f90 2>&1
  echo ""
done


##to run frontend

cd ~/llvm-project/bounds_checker_ui
python3 playground_server.py

##if any error in frontend running then kill the port using 

fuser -k 8000/tcp
