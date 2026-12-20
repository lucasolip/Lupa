# nuitka-project: --standalone
# nuitka-project: --enable-plugin=pyside6
# nuitka-project: --include-package-data=insightface
# nuitka-project: --noinclude-custom-mode=insightface:warning
# nuitka-project: --deployment
# nuitka-project: --output-dir=bin
# nuitka-project: --output-filename=Lupa
# nuitka-project: --product-name=Lupa
# nuitka-project: --product-version=1.0.1
# nuitka-project-if: sys.platform == "win32":
#    nuitka-project: --msvc=latest
#    nuitka-project: --windows-console-mode=disable
#    nuitka-project: --windows-icon-from-ico=icon.png

from PySide6.QtWidgets import QApplication, QSplashScreen
from PySide6.QtCore import QSettings, Qt
from sys import exit, argv
from AppStyles import apply_palette, get_stylesheet, get_theme, make_splash_pixmap

app = QApplication(argv)

settings : QSettings = QSettings("Lupa", "Settings")
theme = get_theme(settings)
splash = QSplashScreen(make_splash_pixmap(theme), Qt.WindowStaysOnTopHint)
splash.show()
app.processEvents()

app.setStyle("Fusion")
app.setStyleSheet(get_stylesheet(theme))
apply_palette(app, theme)

from GalleryApp import GalleryApp
window = GalleryApp(app, settings)
window.show()
splash.finish(window)

exit(app.exec())
