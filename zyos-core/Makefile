export SOURCE_DATE_EPOCH = 1704067200
export TZ = UTC
CFLAGS = -std=c11 -nostdinc -fno-ident -Os -ffreestanding -fpie -fno-stack-protector -mno-red-zone -mgeneral-regs-only -fno-asynchronous-unwind-tables -Wall -Wextra -Werror -Ikernel -Ibuild
OBJ = build/main.o build/startup.o build/ui.o build/platform.o build/apps.o build/theme.o build/security.o build/storage.o build/runtime.o build/zy.o build/pe.o build/net.o build/web.o
ISO = build/ZyOS-Core-x86_64.iso
HEADERS := $(wildcard kernel/*.h boot/*.h)
.PHONY: binaries clean
binaries: build/cd/bios.img build/cd/efi.img
.DEFAULT_GOAL := all
.PHONY: all test
all: $(ISO)
build build/cd:
	mkdir -p $@
build/font.h: tools/fonts.py | build
	python3 $< >$@.tmp && mv $@.tmp $@
build/startup.o: build/boot_art.h
build/boot_art.h: tools/boot_art.py assets/boot-wordmark.svg | build
	python3 $< >$@.tmp && mv $@.tmp $@
build/ui.o: CFLAGS += -O2
build/ui.o: build/font.h build/atom.h build/icons.h
build/icons.h: tools/icons.py assets/icons.svg | build
	python3 $< >$@.tmp && mv $@.tmp $@
build/atom.h: tools/atom.py | build
	python3 $< >$@.tmp && mv $@.tmp $@
build/theme.o: build/style.h
build/style.h: tools/style.py assets/themes.json | build
	python3 tools/style.py >$@.tmp && mv $@.tmp $@
build/%.o: kernel/%.c $(HEADERS) Makefile | build
	$(CC) $(CFLAGS) -c $< -o $@
build/entry.o: boot/entry.asm | build
	nasm -f elf64 $< -o $@
build/kernel.bin: build/entry.o $(OBJ) boot/kernel.ld
	ld -z noexecstack -T boot/kernel.ld -o build/kernel.elf build/entry.o $(OBJ)
	objcopy -O binary build/kernel.elf $@
build/cd/bios.img: boot/cd.asm build/kernel.bin | build/cd
	nasm -f bin $< -o $@
build/efi.o: boot/efi.c $(HEADERS) Makefile | build
	$(CC) $(CFLAGS) -maccumulate-outgoing-args -c $< -o $@
build/BOOTX64.EFI: build/efi.o $(OBJ)
	@if objdump -r $^ | grep -Eq "GOTPCREL|R_X86_64_64"; then echo "Referência absoluta incompatível com UEFI"; exit 1; fi
	ld -mi386pep -nostdlib --entry start_efi --subsystem 10 --image-base 0 --no-insert-timestamp -s -o $@ $^
build/cd/efi.img: build/BOOTX64.EFI Makefile | build/cd
	# ESP de 544 setores para completar um cilindro SeaBIOS (16 x 63).
	@set -eu; bytes=$$(wc -c < "$<"); sectors=$$(( (bytes+2047)/2048*4 + 24 )); \
		if [ "$$sectors" -lt 544 ]; then sectors=544; fi; \
		mformat -i $@ -C -r 5 -N 0x5A590301 -T "$$sectors" ::
	mmd -i $@ ::/EFI ::/EFI/BOOT
	mcopy -i $@ $< ::/EFI/BOOT/
$(ISO): build/cd/bios.img build/cd/efi.img Makefile boot/mbr.asm tools/hybrid.py
	printf Z >build/cd/extent
	xorriso -as mkisofs -quiet --set_all_file_dates 2024010100000000 --modification-date=2024010100000000 -no-pad -V ZYOS_CORE -b bios.img -no-emul-boot -boot-load-size 4 -boot-info-table -eltorito-alt-boot -e efi.img -no-emul-boot -o $@.tmp -graft-points bios.img=build/cd/bios.img efi.img=build/cd/efi.img EFI/BOOT/BOOTX64.EFI=build/cd/extent
	python3 tools/hybrid.py $@.tmp $@
	cd build && sha256sum $(notdir $@) > $(notdir $@).sha256
build/horizonte.png: examples/horizonte.svg | build
	inkscape $< --export-type=png --export-filename=- >$@.tmp && mv $@.tmp $@
test: $(ISO) build/horizonte.png
	python3 tools/test.py
build/ola.exe: examples/ola.asm | build
	nasm -f bin $< -o $@
build/ola.h: build/ola.exe
	python3 -c 'import sys;print(",".join(map(str,sys.stdin.buffer.read())))' <$< >$@
build/pe.o: build/ola.h

.PHONY: verify kit
verify: $(ISO) build/horizonte.png
	python3 tools/verify.py
kit: verify
	python3 tools/kit.py


# Somente saídas conhecidas. Discos de dados, logs e capturas não são descartados.
clean:
	rm -f $(OBJ) build/entry.o build/efi.o build/kernel.elf build/kernel.bin \
		build/BOOTX64.EFI build/cd/bios.img build/cd/efi.img $(ISO) $(ISO).tmp build/cd/extent $(ISO).sha256 \
		build/ola.exe build/ola.h build/horizonte.png build/unit build/validation.json \
		build/font.h build/atom.h build/icons.h build/style.h build/boot_art.h
