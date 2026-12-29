#!/usr/bin/env bash
set -eu
src=$(cd "$(dirname "$0")/firmware" && pwd)
lib=${1:?unpacked BearSSL 0.6}
out=${2:?output directory}
mkdir -p "$out"
cd "$out"
prefix=riscv64-unknown-elf
flags=(-Os -ffreestanding -fno-builtin -fdata-sections -ffunction-sections -fno-stack-protector -fno-pie -march=rv32im -mabi=ilp32 -mstrict-align -mno-div -msmall-data-limit=0 -I"$src" -I"$lib/inc" -I"$lib/src")
"$prefix-gcc" "${flags[@]}" -nostdlib -Wl,-T,"$src/link.ld",--gc-sections,-Map,review.map \
  "$src"/{start.S,verify.c,memory.c} "$lib"/src/{int/i31*.c,int/i32_div32.c,codec/*.c,hash/sha2small.c} \
  "$lib"/src/ec/{ec_p256_m31,ecdsa_atr,ecdsa_i31_bits,ecdsa_i31_vrfy_asn1,ecdsa_i31_vrfy_raw,ec_secp256r1,ec_secp384r1,ec_secp521r1}.c \
  -lgcc -o review.elf
"$prefix-objcopy" -O binary review.elf review.bin
"$prefix-size" review.elf
sha256sum review.bin
