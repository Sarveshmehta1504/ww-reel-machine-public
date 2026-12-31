set -e
clang++ -std=c++17 -O3 -fobjc-arc -framework Metal -framework Foundation runner.mm -o runner
