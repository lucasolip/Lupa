# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'GalleryApp.ui'
##
## Created by: Qt User Interface Compiler version 6.11.1
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QAction, QBrush, QColor, QConicalGradient,
    QCursor, QFont, QFontDatabase, QGradient,
    QIcon, QImage, QKeySequence, QLinearGradient,
    QPainter, QPalette, QPixmap, QRadialGradient,
    QTransform)
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QHBoxLayout, QHeaderView,
    QLineEdit, QListView,
    QMainWindow, QMenuBar, QPushButton, QSizePolicy,
    QSplitter, QStatusBar, QToolButton, QTreeWidget,
    QTreeWidgetItem, QVBoxLayout, QWidget)
import resources_rc

from AppStyles import themed_icon

class Ui_GalleryApp(object):
    def setupUi(self, GalleryApp):
        if not GalleryApp.objectName():
            GalleryApp.setObjectName(u"GalleryApp")
        GalleryApp.resize(739, 620)
        self.actionClear_image_index = QAction(GalleryApp)
        self.actionClear_image_index.setObjectName(u"actionClear_image_index")
        self.actionClear_face_index = QAction(GalleryApp)
        self.actionClear_face_index.setObjectName(u"actionClear_face_index")
        self.actionEnglish = QAction(GalleryApp)
        self.actionEnglish.setObjectName(u"actionEnglish")
        self.actionEspa_ol = QAction(GalleryApp)
        self.actionEspa_ol.setObjectName(u"actionEspa_ol")
        self.actionLight = QAction(GalleryApp)
        self.actionLight.setObjectName(u"actionLight")
        self.actionDark = QAction(GalleryApp)
        self.actionDark.setObjectName(u"actionDark")
        self.actionSystem = QAction(GalleryApp)
        self.actionSystem.setObjectName(u"actionSystem")
        self.central_widget = QWidget(GalleryApp)
        self.central_widget.setObjectName(u"central_widget")
        self.verticalLayout_2 = QVBoxLayout(self.central_widget)
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.splitter = QSplitter(self.central_widget)
        self.splitter.setObjectName(u"splitter")
        self.splitter.setOrientation(Qt.Orientation.Horizontal)
        self.left_panel = QWidget(self.splitter)
        self.left_panel.setObjectName(u"left_panel")
        self.verticalLayout = QVBoxLayout(self.left_panel)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.horizontalLayout.setContentsMargins(-1, 0, -1, -1)
        self.settings_button = QToolButton(self.left_panel)
        self.settings_button.setObjectName(u"settings_button")
        icon = themed_icon(":/icons/gear.svg")
        self.settings_button.setIcon(icon)

        self.horizontalLayout.addWidget(self.settings_button)

        self.add_folder_button = QPushButton(self.left_panel)
        self.add_folder_button.setObjectName(u"add_folder_button")
        icon1 = themed_icon(":/icons/folder-plus.svg")
        self.add_folder_button.setIcon(icon1)

        self.horizontalLayout.addWidget(self.add_folder_button)

        self.manage_faces_button = QPushButton(self.left_panel)
        self.manage_faces_button.setObjectName(u"manage_faces_button")
        icon2 = themed_icon(":/icons/persons.svg")
        self.manage_faces_button.setIcon(icon2)

        self.horizontalLayout.addWidget(self.manage_faces_button)


        self.verticalLayout.addLayout(self.horizontalLayout)

        self.tree_widget = QTreeWidget(self.left_panel)
        __qtreewidgetitem = QTreeWidgetItem()
        __qtreewidgetitem.setText(0, u"1")
        self.tree_widget.setHeaderItem(__qtreewidgetitem)
        self.tree_widget.setObjectName(u"tree_widget")
        self.tree_widget.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.tree_widget.setHeaderHidden(True)

        self.verticalLayout.addWidget(self.tree_widget)

        self.splitter.addWidget(self.left_panel)
        self.right_panel = QWidget(self.splitter)
        self.right_panel.setObjectName(u"right_panel")
        self.verticalLayout_3 = QVBoxLayout(self.right_panel)
        self.verticalLayout_3.setObjectName(u"verticalLayout_3")
        self.search_bar = QLineEdit(self.right_panel)
        self.search_bar.setObjectName(u"search_bar")
        self.search_bar.setEnabled(False)

        self.verticalLayout_3.addWidget(self.search_bar)

        self.grid_widget = QListView(self.right_panel)
        self.grid_widget.setObjectName(u"grid_widget")
        self.grid_widget.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.grid_widget.setDragDropMode(QAbstractItemView.DragDropMode.NoDragDrop)
        self.grid_widget.setDefaultDropAction(Qt.DropAction.IgnoreAction)
        self.grid_widget.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.grid_widget.setIconSize(QSize(200, 200))
        self.grid_widget.setResizeMode(QListView.ResizeMode.Adjust)
        self.grid_widget.setLayoutMode(QListView.LayoutMode.Batched)
        self.grid_widget.setBatchSize(256)
        self.grid_widget.setSpacing(10)
        self.grid_widget.setViewMode(QListView.ViewMode.IconMode)
        self.grid_widget.setAcceptDrops(False)
        self.grid_widget.setDragEnabled(False)

        self.verticalLayout_3.addWidget(self.grid_widget)

        self.widget = QWidget(self.right_panel)
        self.widget.setObjectName(u"widget")
        self.horizontalLayout_2 = QHBoxLayout(self.widget)
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.horizontalLayout_2.setContentsMargins(0, 0, 0, 0)

        self.verticalLayout_3.addWidget(self.widget)

        self.splitter.addWidget(self.right_panel)

        self.verticalLayout_2.addWidget(self.splitter)

        GalleryApp.setCentralWidget(self.central_widget)
        self.menubar = QMenuBar(GalleryApp)
        self.menubar.setObjectName(u"menubar")
        self.menubar.setGeometry(QRect(0, 0, 739, 21))
        GalleryApp.setMenuBar(self.menubar)
        self.status_bar = QStatusBar(GalleryApp)
        self.status_bar.setObjectName(u"status_bar")
        GalleryApp.setStatusBar(self.status_bar)

        self.retranslateUi(GalleryApp)

        QMetaObject.connectSlotsByName(GalleryApp)
    # setupUi

    def retranslateUi(self, GalleryApp):
        GalleryApp.setWindowTitle(QCoreApplication.translate("GalleryApp", u"Lupa", None))
        self.actionClear_image_index.setText(QCoreApplication.translate("GalleryApp", u"Clear image index", None))
        self.actionClear_face_index.setText(QCoreApplication.translate("GalleryApp", u"Clear face index", None))
        self.actionEnglish.setText(QCoreApplication.translate("GalleryApp", u"English", None))
        self.actionEspa_ol.setText(QCoreApplication.translate("GalleryApp", u"Espa\u00f1ol", None))
        self.actionLight.setText(QCoreApplication.translate("GalleryApp", u"Light", None))
        self.actionDark.setText(QCoreApplication.translate("GalleryApp", u"Dark", None))
        self.actionSystem.setText(QCoreApplication.translate("GalleryApp", u"System", None))
        self.settings_button.setText("")
        self.add_folder_button.setText(QCoreApplication.translate("GalleryApp", u"Add Folder", None))
        self.manage_faces_button.setText(QCoreApplication.translate("GalleryApp", u"Manage Faces...", None))
        self.search_bar.setInputMask("")
        self.search_bar.setPlaceholderText(QCoreApplication.translate("GalleryApp", u"Describe what you are looking for (e.g. 'Sunset over mountains')...", None))
    # retranslateUi

