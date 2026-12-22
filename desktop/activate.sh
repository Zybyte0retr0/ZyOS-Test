#!/bin/sh
# Execute no chroot Debian após a cópia do overlay, antes de update-initramfs.
set -eu
theme=/usr/share/plymouth/themes/zyos
if [ -f "$theme/cezbyte-logo.png" ] && ! grep -q 'cezbyte-logo.png' "$theme/zyos.script"; then
    cat >>"$theme/zyos.script" <<'SCRIPT'
logo = Image("cezbyte-logo.png");
side = brand.GetHeight();
width = Math.Int(side * logo.GetWidth() / logo.GetHeight());
symbol = Sprite(logo.Scale(width,side));
symbol.SetPosition(right-width-side/3,base,1);
SCRIPT
fi
plymouth-set-default-theme zyos
test "$(plymouth-set-default-theme)" = zyos
test -f /usr/share/wayland-sessions/plasma.desktop
test -f /usr/share/sddm/themes/breeze/Main.qml
chmod 0755 /usr/local/bin/zyos-desktop
