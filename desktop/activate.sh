#!/bin/sh
# Execute no chroot Debian após a cópia do overlay, antes de update-initramfs.
set -eu
theme=/usr/share/plymouth/themes/zyos
if [ -f "$theme/cezbyte-logo.png" ] && ! grep -q 'cezbyte-logo.png' "$theme/zyos.script"; then
    cat >>"$theme/zyos.script" <<'SCRIPT'
logo = Image("cezbyte-logo.png");
height = Math.Int(Math.Min(w, h) * 0.22);
width = Math.Int(height * logo.GetWidth() / logo.GetHeight());
symbol = Sprite(logo.Scale(width, height));
symbol.SetPosition(x+(w-width)/2, y+(h-title.GetHeight())/2-height-size/3, 1);
SCRIPT
fi
plymouth-set-default-theme zyos
test "$(plymouth-set-default-theme)" = zyos
test -f /usr/share/wayland-sessions/plasma.desktop
test -f /usr/share/sddm/themes/breeze/Main.qml
chmod 0755 /usr/local/bin/zyos-desktop
python3 -I /usr/local/lib/zyos/icons
# A tela de login lê cores e tema da conta sddm. Só aparência: PAM não muda.
home=$(getent passwd sddm | cut -d: -f6)
install -d -m700 -o sddm -g sddm "$home/.config"
{
    printf '[General]\nColorScheme=CEZBYTE\nfont=Inter,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1\n\n[Icons]\nTheme=cezbyte\n\n'
    cat /usr/share/color-schemes/CEZBYTE.colors
} >"$home/.config/kdeglobals"
printf '[Theme]\nname=cezbyte\n' >"$home/.config/plasmarc"
chown sddm:sddm "$home/.config/kdeglobals" "$home/.config/plasmarc"
