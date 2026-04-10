# Nama  : Rifky Akbar Utomo Putra
# NIM   : F1D02310149
# Kelas : D

import sys
from PySide6.QtWidgets import (QApplication, QMainWindow, QTextEdit, QFileDialog, 
                               QFontDialog, QMessageBox, QDialog, QVBoxLayout, 
                               QHBoxLayout, QLabel, QLineEdit, QPushButton, QToolBar)
from PySide6.QtGui import QAction, QKeySequence, QTextCursor
from PySide6.QtCore import Qt, QFileInfo

class FindReplaceDialog(QDialog):
    def __init__(self, text_edit, parent=None):
        super().__init__(parent)
        self.text_edit = text_edit 
        self.setup_ui()

    def setup_ui(self):
        self.setWindowTitle("Find & Replace")
        self.setFixedSize(350, 150)
        
        layout = QVBoxLayout(self)
        
        layout_find = QHBoxLayout()
        layout_find.addWidget(QLabel("Find:"))
        self.input_find = QLineEdit()
        layout_find.addWidget(self.input_find)
        layout.addLayout(layout_find)
        
        layout_replace = QHBoxLayout()
        layout_replace.addWidget(QLabel("Replace:"))
        self.input_replace = QLineEdit()
        layout_replace.addWidget(self.input_replace)
        layout.addLayout(layout_replace)
        
        layout_btn = QHBoxLayout()
        self.btn_find = QPushButton("Find Next")
        self.btn_replace = QPushButton("Replace")
        self.btn_replace_all = QPushButton("Replace All")
        
        layout_btn.addWidget(self.btn_find)
        layout_btn.addWidget(self.btn_replace)
        layout_btn.addWidget(self.btn_replace_all)
        layout.addLayout(layout_btn)
        
        self.btn_find.clicked.connect(self.find_next)
        self.btn_replace.clicked.connect(self.replace)
        self.btn_replace_all.clicked.connect(self.replace_all)

    def find_next(self):
        kata_dicari = self.input_find.text()
        if kata_dicari:
            ketemu = self.text_edit.find(kata_dicari)
            if not ketemu:
                self.text_edit.moveCursor(QTextCursor.Start)
                if not self.text_edit.find(kata_dicari):
                    QMessageBox.information(self, "Find", f"Tidak dapat menemukan '{kata_dicari}'")

    def replace(self):
        kata_pengganti = self.input_replace.text()
        cursor = self.text_edit.textCursor()
        if cursor.hasSelection():
            cursor.insertText(kata_pengganti)
        self.find_next()

    def replace_all(self):
        kata_dicari = self.input_find.text()
        kata_pengganti = self.input_replace.text()
        if not kata_dicari: return
        
        self.text_edit.moveCursor(QTextCursor.Start)
        hitung = 0
        while self.text_edit.find(kata_dicari):
            self.text_edit.textCursor().insertText(kata_pengganti)
            hitung += 1
            
        QMessageBox.information(self, "Replace All", f"Berhasil mengganti {hitung} kata.")

class NotepadClone(QMainWindow):
    def __init__(self):
        super().__init__()
        self.file_saat_ini = None 
        self.setup_ui()
        self.update_judul()

    def setup_ui(self):
        self.resize(850, 550)

        self.setStyleSheet("""
            QMainWindow { background-color: #f5f6fa; }
            QTextEdit { 
                background-color: white; 
                font-family: 'Consolas', 'Courier New', monospace; 
                font-size: 14px; 
                border: none;
                padding: 10px;
                selection-background-color: #3498db;
                selection-color: white;
            }
            QMenuBar { 
                background-color: #2c3e50; 
                color: white; 
                padding: 4px; 
                font-weight: bold;
            }
            QMenuBar::item:selected { background-color: #34495e; }
            QMenu { background-color: white; color: #333; border: 1px solid #bdc3c7; }
            QMenu::item:selected { background-color: #3498db; color: white; }
            
            /* Tampilan Toolbar Khusus */
            QToolBar { 
                background-color: #f1f2f6; 
                border-bottom: 1px solid #dcdde1; 
                padding: 5px; 
                spacing: 4px;
            }
            QToolButton { 
                padding: 5px 10px; 
                border-radius: 4px; 
                border: 1px solid #dcdde1;
                background-color: white;
                font-size: 13px;
                color: #2c3e50;
            }
            QToolButton:hover { background-color: #ecf0f1; border: 1px solid #bdc3c7; }
            
            /* Garis Pemisah di Toolbar */
            QToolBar::separator {
                width: 1px;
                background-color: #bdc3c7;
                margin: 4px 8px;
            }
            
            QStatusBar { background-color: #ecf0f1; color: #7f8c8d; font-size: 12px; font-weight: bold; padding-left: 10px; }
        """)

        self.text_edit = QTextEdit()
        self.setCentralWidget(self.text_edit)
        
        self.text_edit.document().modificationChanged.connect(self.update_judul)
        self.text_edit.textChanged.connect(self.update_status)
        self.text_edit.cursorPositionChanged.connect(self.update_status)

        self.buat_actions()
        self.buat_menus()
        self.buat_toolbar()
        
        self.status_bar = self.statusBar()
        self.label_status = QLabel("Baris: 1 | Karakter: 0")
        self.status_bar.addPermanentWidget(self.label_status)

    def buat_actions(self):
        self.act_new = QAction("📄 New", self)
        self.act_new.setShortcut(QKeySequence.New)
        self.act_new.triggered.connect(self.file_new)

        self.act_open = QAction("📂 Open", self)
        self.act_open.setShortcut(QKeySequence.Open)
        self.act_open.triggered.connect(self.file_open)

        self.act_save = QAction("💾 Save", self)
        self.act_save.setShortcut(QKeySequence.Save)
        self.act_save.triggered.connect(self.file_save)

        self.act_save_as = QAction("💾 Save As...", self)
        self.act_save_as.setShortcut(QKeySequence.SaveAs)
        self.act_save_as.triggered.connect(self.file_save_as)

        self.act_undo = QAction("↩ Undo", self)
        self.act_undo.setShortcut(QKeySequence.Undo)
        self.act_undo.triggered.connect(self.text_edit.undo)

        self.act_redo = QAction("↪ Redo", self)
        self.act_redo.setShortcut(QKeySequence.Redo)
        self.act_redo.triggered.connect(self.text_edit.redo)

        self.act_cut = QAction("✂ Cut", self)
        self.act_cut.setShortcut(QKeySequence.Cut)
        self.act_cut.triggered.connect(self.text_edit.cut)

        self.act_copy = QAction("📋 Copy", self)
        self.act_copy.setShortcut(QKeySequence.Copy)
        self.act_copy.triggered.connect(self.text_edit.copy)

        self.act_paste = QAction("📌 Paste", self)
        self.act_paste.setShortcut(QKeySequence.Paste)
        self.act_paste.triggered.connect(self.text_edit.paste)
        
        self.act_select_all = QAction("☑ Select All", self)
        self.act_select_all.setShortcut(QKeySequence.SelectAll)
        self.act_select_all.triggered.connect(self.text_edit.selectAll)

        self.act_font = QAction("Font...", self)
        self.act_font.triggered.connect(self.format_font)

        self.act_wrap = QAction("Word Wrap", self)
        self.act_wrap.setCheckable(True)
        self.act_wrap.setChecked(True) 
        self.act_wrap.triggered.connect(self.format_wrap)
        
        self.act_find = QAction("🔍 Find", self)
        self.act_find.setShortcut(QKeySequence.Find)
        self.act_find.triggered.connect(self.buka_find_replace)

    def buat_menus(self):
        menubar = self.menuBar()
        
        menu_file = menubar.addMenu("File")
        menu_file.addAction(self.act_new)
        menu_file.addAction(self.act_open)
        menu_file.addAction(self.act_save)
        menu_file.addAction(self.act_save_as)
        menu_file.addSeparator()
        act_exit = QAction("Exit", self)
        act_exit.triggered.connect(self.close)
        menu_file.addAction(act_exit)

        menu_edit = menubar.addMenu("Edit")
        menu_edit.addAction(self.act_undo)
        menu_edit.addAction(self.act_redo)
        menu_edit.addSeparator()
        menu_edit.addAction(self.act_cut)
        menu_edit.addAction(self.act_copy)
        menu_edit.addAction(self.act_paste)
        menu_edit.addSeparator()
        menu_edit.addAction(self.act_select_all)
        menu_edit.addSeparator()
        menu_edit.addAction(self.act_find)

        menu_format = menubar.addMenu("Format")
        menu_format.addAction(self.act_wrap)
        menu_format.addAction(self.act_font)

        menu_help = menubar.addMenu("Help")
        act_about = QAction("About Notepad Clone", self)
        act_about.triggered.connect(lambda: QMessageBox.information(self, "About", "Notepad Clone v1.0\nDibuat oleh: Rifky Akbar Utomo Putra"))
        menu_help.addAction(act_about)

    def buat_toolbar(self):
        toolbar = QToolBar("Main Toolbar")
        toolbar.setMovable(False)
        toolbar.setToolButtonStyle(Qt.ToolButtonTextOnly)
        self.addToolBar(toolbar)
        
        toolbar.addAction(self.act_new)
        toolbar.addAction(self.act_open)
        toolbar.addAction(self.act_save)
        toolbar.addSeparator()
        toolbar.addAction(self.act_cut)
        toolbar.addAction(self.act_copy)
        toolbar.addAction(self.act_paste)
        toolbar.addSeparator()
        toolbar.addAction(self.act_find)

    def cek_perubahan_sebelum_tutup(self):
        if self.text_edit.document().isModified():
            jawaban = QMessageBox.warning(
                self, "Notepad Clone",
                "Ada perubahan yang belum disimpan.\nIngin menyimpannya sekarang?",
                QMessageBox.Save | QMessageBox.Discard | QMessageBox.Cancel
            )
            if jawaban == QMessageBox.Save:
                return self.file_save()
            elif jawaban == QMessageBox.Cancel:
                return False
        return True

    def file_new(self):
        if self.cek_perubahan_sebelum_tutup():
            self.text_edit.clear()
            self.file_saat_ini = None
            self.text_edit.document().setModified(False)
            self.update_judul()

    def file_open(self):
        if self.cek_perubahan_sebelum_tutup():
            path_file, _ = QFileDialog.getOpenFileName(self, "Buka File", "", "Text Files (*.txt);;All Files (*)")
            if path_file:
                try:
                    with open(path_file, 'r', encoding='utf-8') as file:
                        teks = file.read()
                        self.text_edit.setText(teks)
                        self.file_saat_ini = path_file
                        self.text_edit.document().setModified(False)
                        self.update_judul()
                except Exception as e:
                    QMessageBox.critical(self, "Error", f"Gagal membuka file:\n{e}")

    def file_save(self):
        if self.file_saat_ini is None:
            return self.file_save_as() 
        else:
            return self.simpan_ke_path(self.file_saat_ini)

    def file_save_as(self):
        path_file, _ = QFileDialog.getSaveFileName(self, "Simpan File", "", "Text Files (*.txt);;All Files (*)")
        if path_file:
            return self.simpan_ke_path(path_file)
        return False

    def simpan_ke_path(self, path):
        try:
            with open(path, 'w', encoding='utf-8') as file:
                teks = self.text_edit.toPlainText()
                file.write(teks)
                self.file_saat_ini = path
                self.text_edit.document().setModified(False)
                self.update_judul()
                return True
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Gagal menyimpan file:\n{e}")
            return False

    def format_font(self):
        ok, font = QFontDialog.getFont(self.text_edit.font(), self, "Pilih Font")
        if ok:
            self.text_edit.setFont(font)

    def format_wrap(self):
        if self.act_wrap.isChecked():
            self.text_edit.setLineWrapMode(QTextEdit.WidgetWidth)
        else:
            self.text_edit.setLineWrapMode(QTextEdit.NoWrap)

    def buka_find_replace(self):
        dialog = FindReplaceDialog(self.text_edit, self)
        dialog.show()

    def update_judul(self):
        nama_file = "dokumen.txt" if not self.file_saat_ini else QFileInfo(self.file_saat_ini).fileName()
        tanda_bintang = "*" if self.text_edit.document().isModified() else ""
        self.setWindowTitle(f"{nama_file}{tanda_bintang} - Notepad")

    def update_status(self):
        kursor = self.text_edit.textCursor()
        baris = kursor.blockNumber() + 1
        total_karakter = len(self.text_edit.toPlainText())
        self.label_status.setText(f"Baris: {baris} | Karakter: {total_karakter}")

    def closeEvent(self, event):
        if self.cek_perubahan_sebelum_tutup():
            event.accept()
        else:
            event.ignore()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = NotepadClone()
    window.show()
    sys.exit(app.exec())