// Painel único do CEZBYTE. O Plasma só executa este script sem layout prévio,
// então reabrir a sessão não duplica painel nem favoritos.

// Fonte única dos favoritos. Num perfil novo o Kickoff grava o padrão do próprio
// main.xml antes deste writeConfig, por isso linux/configure copia esta lista
// para lá. Mantenha a declaração em uma linha.
var favorites = ["chromium.desktop", "org.kde.dolphin.desktop", "org.kde.konsole.desktop", "systemsettings.desktop", "org.kde.kate.desktop", "zyos-developer.desktop", "zyos-control.desktop"];

var panel = new Panel;
panel.location = "bottom";
panel.height = 48;
panel.floating = true;
panel.lengthMode = "fill";
panel.hiding = "none";

// Com dois espaçadores flexíveis, o Plasma centraliza o conjunto entre eles na tela.
panel.addWidget("org.kde.plasma.panelspacer");

var kickoff = panel.addWidget("org.kde.plasma.kickoff");
kickoff.currentConfigGroup = ["General"];
kickoff.writeConfig("favorites", favorites);
kickoff.writeConfig("icon", "zyos");
kickoff.globalShortcut = "Alt+F1";

var tasks = panel.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("launchers", ["applications:org.kde.dolphin.desktop", "applications:chromium.desktop", "applications:org.kde.konsole.desktop"]);

panel.addWidget("org.kde.plasma.panelspacer");
panel.addWidget("org.kde.plasma.systemtray");
panel.addWidget("org.kde.plasma.digitalclock");

var allDesktops = desktopsForActivity(currentActivity());
for (var i = 0; i < allDesktops.length; i++) {
    allDesktops[i].wallpaperPlugin = "org.kde.image";
    allDesktops[i].currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    allDesktops[i].writeConfig("Image", "file:///usr/share/wallpapers/ZyOS/CEZBYTE.png");
}
