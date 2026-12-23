// Painel único do CEZBYTE. O Plasma só executa este script sem layout prévio,
// então reabrir a sessão não duplica painel nem favoritos.

// Fonte única dos favoritos. O menu pode gravar o padrão do próprio main.xml antes
// deste writeConfig, por isso os dois precisam ser iguais (desktop/test.py confere).
// Mantenha a declaração em uma linha.
var favorites = ["chromium.desktop", "org.kde.dolphin.desktop", "org.kde.konsole.desktop", "systemsettings.desktop", "org.kde.kate.desktop", "zyos-developer.desktop", "zyos-control.desktop"];

var panel = new Panel;
panel.location = "bottom";
panel.height = 52;
panel.floating = true;
panel.lengthMode = "fill";
panel.hiding = "none";
// A transparência fixa vem de etc/skel/.config/plasmashellrc: o Plasma 6.3 ignora panel.opacity aqui.

// Com dois espaçadores flexíveis, o Plasma centraliza o conjunto entre eles na tela.
panel.addWidget("org.kde.plasma.panelspacer");

var launcher = panel.addWidget("org.cezbyte.launcher");
launcher.currentConfigGroup = ["General"];
launcher.writeConfig("favorites", favorites);
launcher.globalShortcut = "Alt+F1";

var tasks = panel.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("launchers", ["applications:org.kde.dolphin.desktop", "applications:chromium.desktop", "applications:org.kde.konsole.desktop"]);

panel.addWidget("org.kde.plasma.panelspacer");
panel.addWidget("org.kde.plasma.systemtray");
panel.addWidget("org.cezbyte.controlcenter");

var clock = panel.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("autoFontAndSize", false);
clock.writeConfig("fontFamily", "Inter");
clock.writeConfig("fontSize", 11);

var allDesktops = desktopsForActivity(currentActivity());
for (var i = 0; i < allDesktops.length; i++) {
    allDesktops[i].wallpaperPlugin = "org.kde.image";
    allDesktops[i].currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    allDesktops[i].writeConfig("Image", "file:///usr/share/wallpapers/ZyOS-BlackGlass");
}
