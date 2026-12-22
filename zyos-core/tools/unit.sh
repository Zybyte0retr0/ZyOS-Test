#!/bin/sh
set -eu
make build/ola.h
cc -std=c11 -g -O1 -Wall -Wextra -Werror -fno-omit-frame-pointer \
   -fsanitize=address,undefined -fno-sanitize-recover=all -Ikernel -Ibuild \
   tools/unit.c kernel/zy.c kernel/runtime.c kernel/pe.c -o build/unit
build/unit
bash optional/test-play.sh
