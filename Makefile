.DEFAULT_GOAL := help
.PHONY: help dependencies doctor build iso test test-bios test-uefi test-usb checksums release clean legacy theme theme-check
help:
	@echo 'ZyOS Linux · dependencies doctor build iso test test-bios test-uefi test-usb checksums release clean legacy theme theme-check'
dependencies:
	@echo 'Debian 13 / Ubuntu 24.04 com Docker e pacote grub-common grub-pc-bin grub-efi-amd64-bin xorriso mtools squashfs-tools qemu-system-x86 ovmf seabios python3'
doctor:
	python3 -c "import PIL.Image"
	@for t in docker grub-mkstandalone grub-script-check sqfstar unsquashfs xorriso mformat mmd mcopy python3 qemu-system-x86_64; do command -v $$t || exit 1; done
	docker info >/dev/null
build iso: doctor
	bash linux/build
test-bios:
	python3 tests/next/boot.py bios cd
test-uefi:
	python3 tests/next/boot.py uefi cd
test-usb:
	python3 tests/next/boot.py bios usb
	python3 tests/next/boot.py uefi usb
test: checksums test-bios test-uefi test-usb
checksums:
	cd out/next && sha256sum -c SHA256SUMS.txt
release: test
	bash linux/release
clean:
	test ! -L out && test ! -L out/next && rm -rf -- out/next
legacy:
	$(MAKE) -f Makefile.legacy iso
theme:
	python3 desktop/theme/generate.py
theme-check:
	python3 tests/next/visual.py
	python3 desktop/theme/generate.py --check
