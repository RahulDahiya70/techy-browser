"""
Techy Browser - A Professional Web Browser
Built with Python and PyQt5
"""

import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QTabWidget, QToolBar, 
                             QAction, QLineEdit, QComboBox, QProgressBar, 
                             QLabel, QVBoxLayout, QWidget, QMessageBox,
                             QFileDialog, QInputDialog, QListWidget)
from PyQt5.QtCore import QUrl, Qt, QTimer
from PyQt5.QtWebEngineWidgets import QWebEngineView, QWebEnginePage
from PyQt5.QtGui import QIcon, QFont
import json
import os

# Default home page
DEFAULT_HOME = "https://www.google.com"

class WebEnginePage(QWebEnginePage):
    """Custom WebEnginePage to handle errors and downloads"""
    def acceptNavigationRequest(self, url, type_, isMainFrame):
        if type_ == QWebEnginePage.NavigationTypeLinkClicked:
            self.view().setUrl(url)
            return False
        return super().acceptNavigationRequest(url, type_, isMainFrame)

class BrowserTab(QWidget):
    """Individual browser tab"""
    def __init__(self, home_url=DEFAULT_HOME, parent=None):
        super().__init__(parent)
        self.layout = QVBoxLayout()
        self.layout.setContentsMargins(0, 0, 0, 0)
        
        # Create web view
        self.web_view = QWebEngineView()
        self.page = WebEnginePage(self.web_view)
        self.web_view.setPage(self.page)
        self.web_view.setUrl(QUrl(home_url))
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setMaximumHeight(2)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: none;
                background: transparent;
            }
            QProgressBar::chunk {
                background-color: #00a8ff;
            }
        """)
        
        # Layout
        self.layout.addWidget(self.progress_bar)
        self.layout.addWidget(self.web_view)
        self.setLayout(self.layout)
        
        # Connect signals
        self.web_view.loadProgress.connect(self.progress_bar.setValue)
        self.web_view.loadFinished.connect(self.progress_bar.hide)
        self.web_view.loadStarted.connect(self.progress_bar.show)
        
        # Title changed callback
        self.title_changed_callback = None
        self.url_changed_callback = None
        self.web_view.titleChanged.connect(self._title_changed)
        self.web_view.urlChanged.connect(self._url_changed)
    
    def _title_changed(self, title):
        if self.title_changed_callback:
            self.title_changed_callback(title)
    
    def _url_changed(self, url):
        if self.url_changed_callback:
            self.url_changed_callback(url)
    
    def set_title_changed_callback(self, callback):
        self.title_changed_callback = callback
    
    def set_url_changed_callback(self, callback):
        self.url_changed_callback = callback


class TechyBrowser(QMainWindow):
    """Main Browser Window"""
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Techy Browser")
        self.setGeometry(100, 100, 1200, 800)
        
        # Data storage
        self.bookmarks = []
        self.history = []
        self.load_data()
        
        # UI Setup
        self.setup_ui()
        self.apply_dark_theme()
        
        # Create first tab
        self.add_new_tab(DEFAULT_HOME, "New Tab")
    
    def setup_ui(self):
        """Setup the user interface"""
        # Central widget
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        
        # Main layout
        self.main_layout = QVBoxLayout()
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.central_widget.setLayout(self.main_layout)
        
        # Tab widget
        self.tab_widget = QTabWidget()
        self.tab_widget.setDocumentMode(True)
        self.tab_widget.setTabsClosable(True)
        self.tab_widget.tabCloseRequested.connect(self.close_current_tab)
        self.tab_widget.currentChanged.connect(self.current_tab_changed)
        self.main_layout.addWidget(self.tab_widget)
        
        # Toolbar
        self.setup_toolbar()
        
        # Menu bar
        self.setup_menu_bar()
        
        # Status bar
        self.status_bar = QLabel("Ready")
        self.statusBar().addPermanentWidget(self.status_bar)
    
    def setup_toolbar(self):
        """Setup the navigation toolbar"""
        self.toolbar = QToolBar("Navigation")
        self.toolbar.setMovable(False)
        self.addToolBar(self.toolbar)
        
        # Back button
        self.back_btn = QAction("◀", self)
        self.back_btn.setToolTip("Back")
        self.back_btn.triggered.connect(self.go_back)
        self.toolbar.addAction(self.back_btn)
        
        # Forward button
        self.forward_btn = QAction("▶", self)
        self.forward_btn.setToolTip("Forward")
        self.forward_btn.triggered.connect(self.go_forward)
        self.toolbar.addAction(self.forward_btn)
        
        # Refresh button
        self.refresh_btn = QAction("↻", self)
        self.refresh_btn.setToolTip("Refresh")
        self.refresh_btn.triggered.connect(self.refresh_page)
        self.toolbar.addAction(self.refresh_btn)
        
        # Home button
        self.home_btn = QAction("🏠", self)
        self.home_btn.setToolTip("Home")
        self.home_btn.triggered.connect(self.go_home)
        self.toolbar.addAction(self.home_btn)
        
        # Stop button
        self.stop_btn = QAction("✕", self)
        self.stop_btn.setToolTip("Stop")
        self.stop_btn.triggered.connect(self.stop_loading)
        self.toolbar.addAction(self.stop_btn)
        
        # URL bar
        self.url_bar = QLineEdit()
        self.url_bar.setPlaceholderText("Enter URL or search...")
        self.url_bar.returnPressed.connect(self.navigate_to_url)
        self.url_bar.setStyleSheet("""
            QLineEdit {
                padding: 5px 10px;
                border-radius: 5px;
                background: #2d2d2d;
                color: #ffffff;
                border: 1px solid #3d3d3d;
            }
            QLineEdit:focus {
                border: 1px solid #00a8ff;
            }
        """)
        self.toolbar.addWidget(self.url_bar)
        
        # Zoom controls
        self.zoom_out_btn = QAction("-", self)
        self.zoom_out_btn.setToolTip("Zoom Out")
        self.zoom_out_btn.triggered.connect(self.zoom_out)
        self.toolbar.addAction(self.zoom_out_btn)
        
        self.zoom_in_btn = QAction("+", self)
        self.zoom_in_btn.setToolTip("Zoom In")
        self.zoom_in_btn.triggered.connect(self.zoom_in)
        self.toolbar.addAction(self.zoom_in_btn)
        
        # New tab button
        self.new_tab_btn = QAction("+", self)
        self.new_tab_btn.setToolTip("New Tab")
        self.new_tab_btn.triggered.connect(lambda: self.add_new_tab(DEFAULT_HOME, "New Tab"))
        self.toolbar.addAction(self.new_tab_btn)
    
    def setup_menu_bar(self):
        """Setup the menu bar"""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("File")
        
        new_tab_action = QAction("New Tab", self)
        new_tab_action.setShortcut("Ctrl+T")
        new_tab_action.triggered.connect(lambda: self.add_new_tab(DEFAULT_HOME, "New Tab"))
        file_menu.addAction(new_tab_action)
        
        close_tab_action = QAction("Close Tab", self)
        close_tab_action.setShortcut("Ctrl+W")
        close_tab_action.triggered.connect(self.close_current_tab)
        file_menu.addAction(close_tab_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("Exit", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Edit menu
        edit_menu = menubar.addMenu("Edit")
        
        find_action = QAction("Find", self)
        find_action.setShortcut("Ctrl+F")
        find_action.triggered.connect(self.find_on_page)
        edit_menu.addAction(find_action)
        
        # View menu
        view_menu = menubar.addMenu("View")
        
        zoom_in_action = QAction("Zoom In", self)
        zoom_in_action.setShortcut("Ctrl+=")
        zoom_in_action.triggered.connect(self.zoom_in)
        view_menu.addAction(zoom_in_action)
        
        zoom_out_action = QAction("Zoom Out", self)
        zoom_out_action.setShortcut("Ctrl+-")
        zoom_out_action.triggered.connect(self.zoom_out)
        view_menu.addAction(zoom_out_action)
        
        reset_zoom_action = QAction("Reset Zoom", self)
        reset_zoom_action.setShortcut("Ctrl+0")
        reset_zoom_action.triggered.connect(self.reset_zoom)
        view_menu.addAction(reset_zoom_action)
        
        view_menu.addSeparator()
        
        source_action = QAction("View Source", self)
        source_action.triggered.connect(self.view_source)
        view_menu.addAction(source_action)
        
        # Bookmarks menu
        bookmarks_menu = menubar.addMenu("Bookmarks")
        
        add_bookmark_action = QAction("Add Bookmark", self)
        add_bookmark_action.setShortcut("Ctrl+D")
        add_bookmark_action.triggered.connect(self.add_bookmark)
        bookmarks_menu.addAction(add_bookmark_action)
        
        manage_bookmarks_action = QAction("Manage Bookmarks", self)
        manage_bookmarks_action.triggered.connect(self.manage_bookmarks)
        bookmarks_menu.addAction(manage_bookmarks_action)
        
        # History menu
        history_menu = menubar.addMenu("History")
        
        show_history_action = QAction("Show History", self)
        show_history_action.triggered.connect(self.show_history)
        history_menu.addAction(show_history_action)
        
        clear_history_action = QAction("Clear History", self)
        clear_history_action.triggered.connect(self.clear_history)
        history_menu.addAction(clear_history_action)
        
        # Tools menu
        tools_menu = menubar.addMenu("Tools")
        
        downloads_action = QAction("Downloads", self)
        downloads_action.triggered.connect(self.show_downloads)
        tools_menu.addAction(downloads_action)
        
        settings_action = QAction("Settings", self)
        settings_action.triggered.connect(self.show_settings)
        tools_menu.addAction(settings_action)
        
        # Help menu
        help_menu = menubar.addMenu("Help")
        
        about_action = QAction("About Techy Browser", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
        
        shortcuts_action = QAction("Keyboard Shortcuts", self)
        shortcuts_action.triggered.connect(self.show_shortcuts)
        help_menu.addAction(shortcuts_action)
    
    def apply_dark_theme(self):
        """Apply professional dark theme"""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1e1e1e;
            }
            QToolBar {
                background-color: #2d2d2d;
                border: none;
                spacing: 5px;
                padding: 5px;
            }
            QToolBar QToolButton {
                background-color: #3d3d3d;
                color: #ffffff;
                border: none;
                padding: 5px 10px;
                border-radius: 3px;
            }
            QToolBar QToolButton:hover {
                background-color: #4d4d4d;
            }
            QTabWidget::pane {
                border: none;
                background-color: #1e1e1e;
            }
            QTabBar::tab {
                background-color: #2d2d2d;
                color: #ffffff;
                padding: 8px 15px;
                border: none;
                border-top-left-radius: 3px;
                border-top-right-radius: 3px;
            }
            QTabBar::tab:selected {
                background-color: #1e1e1e;
                border-bottom: 2px solid #00a8ff;
            }
            QTabBar::tab:hover {
                background-color: #3d3d3d;
            }
            QMenuBar {
                background-color: #2d2d2d;
                color: #ffffff;
                border: none;
            }
            QMenuBar::item:selected {
                background-color: #3d3d3d;
            }
            QMenu {
                background-color: #2d2d2d;
                color: #ffffff;
                border: 1px solid #3d3d3d;
            }
            QMenu::item:selected {
                background-color: #3d3d3d;
            }
            QStatusBar {
                background-color: #2d2d2d;
                color: #ffffff;
            }
            QLabel {
                color: #ffffff;
            }
            QMessageBox {
                background-color: #2d2d2d;
            }
            QMessageBox QLabel {
                color: #ffffff;
            }
        """)
    
    def add_new_tab(self, url, title):
        """Add a new browser tab"""
        tab = BrowserTab(url)
        
        # Set callbacks
        tab.set_title_changed_callback(lambda t: self.update_tab_title(self.tab_widget.count(), t))
        tab.set_url_changed_callback(lambda u: self.update_url_bar(u))
        
        # Add tab
        index = self.tab_widget.addTab(tab, title)
        self.tab_widget.setCurrentIndex(index)
        
        # Add to history
        self.add_to_history(url, title)
    
    def update_tab_title(self, index, title):
        """Update the tab title"""
        if index >= 0 and index < self.tab_widget.count():
            self.tab_widget.setTabText(index, title[:30] + "..." if len(title) > 30 else title)
    
    def update_url_bar(self, url):
        """Update the URL bar with current URL"""
        self.url_bar.setText(url.toString())
    
    def current_tab_changed(self, index):
        """Handle tab change"""
        if index >= 0:
            current_tab = self.tab_widget.widget(index)
            if current_tab:
                self.url_bar.setText(current_tab.web_view.url().toString())
    
    def close_current_tab(self):
        """Close the current tab"""
        if self.tab_widget.count() > 1:
            self.tab_widget.removeTab(self.tab_widget.currentIndex())
        else:
            # Don't close the last tab, just go to home
            self.go_home()
    
    def get_current_tab(self):
        """Get the current browser tab"""
        return self.tab_widget.widget(self.tab_widget.currentIndex())
    
    def navigate_to_url(self):
        """Navigate to the URL in the URL bar"""
        url = self.url_bar.text().strip()
        if not url:
            return
        
        # Add https:// if no protocol
        if not url.startswith(('http://', 'https://', 'file://')):
            # Check if it's a search query
            if ' ' in url or '.' not in url:
                url = f"https://www.google.com/search?q={url}"
            else:
                url = f"https://{url}"
        
        current_tab = self.get_current_tab()
        if current_tab:
            current_tab.web_view.setUrl(QUrl(url))
            self.add_to_history(url, current_tab.web_view.title())
    
    def go_back(self):
        """Go back in history"""
        current_tab = self.get_current_tab()
        if current_tab:
            current_tab.web_view.back()
    
    def go_forward(self):
        """Go forward in history"""
        current_tab = self.get_current_tab()
        if current_tab:
            current_tab.web_view.forward()
    
    def refresh_page(self):
        """Refresh the current page"""
        current_tab = self.get_current_tab()
        if current_tab:
            current_tab.web_view.reload()
    
    def go_home(self):
        """Go to home page"""
        current_tab = self.get_current_tab()
        if current_tab:
            current_tab.web_view.setUrl(QUrl(DEFAULT_HOME))
    
    def stop_loading(self):
        """Stop page loading"""
        current_tab = self.get_current_tab()
        if current_tab:
            current_tab.web_view.stop()
    
    def zoom_in(self):
        """Zoom in"""
        current_tab = self.get_current_tab()
        if current_tab:
            current_tab.web_view.setZoomFactor(current_tab.web_view.zoomFactor() + 0.1)
    
    def zoom_out(self):
        """Zoom out"""
        current_tab = self.get_current_tab()
        if current_tab:
            current_tab.web_view.setZoomFactor(current_tab.web_view.zoomFactor() - 0.1)
    
    def reset_zoom(self):
        """Reset zoom to default"""
        current_tab = self.get_current_tab()
        if current_tab:
            current_tab.web_view.setZoomFactor(1.0)
    
    def find_on_page(self):
        """Find text on page"""
        text, ok = QInputDialog.getText(self, "Find", "Enter text to find:")
        if ok and text:
            # Note: QWebEngineView doesn't have built-in find yet
            self.status_bar.setText(f"Searching for: {text}")
    
    def view_source(self):
        """View page source"""
        current_tab = self.get_current_tab()
        if current_tab:
            current_tab.web_view.page().toHtml(lambda html: self.show_source(html))
    
    def show_source(self, html):
        """Show page source in new window"""
        from PyQt5.QtWidgets import QDialog, QTextEdit
        dialog = QDialog(self)
        dialog.setWindowTitle("Page Source")
        dialog.setGeometry(200, 200, 800, 600)
        layout = QVBoxLayout()
        text_edit = QTextEdit()
        text_edit.setReadOnly(True)
        text_edit.setPlainText(html)
        layout.addWidget(text_edit)
        dialog.setLayout(layout)
        dialog.exec_()
    
    def add_bookmark(self):
        """Add current page to bookmarks"""
        current_tab = self.get_current_tab()
        if current_tab:
            url = current_tab.web_view.url().toString()
            title = current_tab.web_view.title()
            
            # Check if already bookmarked
            for bm in self.bookmarks:
                if bm['url'] == url:
                    QMessageBox.information(self, "Bookmark", "This page is already bookmarked!")
                    return
            
            self.bookmarks.append({'url': url, 'title': title})
            self.save_data()
            QMessageBox.information(self, "Bookmark", f"Bookmarked: {title}")
    
    def manage_bookmarks(self):
        """Manage bookmarks"""
        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QPushButton, QListWidget
        
        dialog = QDialog(self)
        dialog.setWindowTitle("Manage Bookmarks")
        dialog.setGeometry(200, 200, 500, 400)
        layout = QVBoxLayout()
        
        list_widget = QListWidget()
        for bm in self.bookmarks:
            list_widget.addItem(f"{bm['title']} - {bm['url']}")
        layout.addWidget(list_widget)
        
        def open_bookmark():
            item = list_widget.currentItem()
            if item:
                text = item.text()
                url = text.split(" - ")[-1]
                self.add_new_tab(url, "Bookmark")
        
        def delete_bookmark():
            current_row = list_widget.currentRow()
            if current_row >= 0:
                self.bookmarks.pop(current_row)
                self.save_data()
                list_widget.takeItem(current_row)
        
        open_btn = QPushButton("Open")
        open_btn.clicked.connect(open_bookmark)
        layout.addWidget(open_btn)
        
        delete_btn = QPushButton("Delete")
        delete_btn.clicked.connect(delete_bookmark)
        layout.addWidget(delete_btn)
        
        dialog.setLayout(layout)
        dialog.exec_()
    
    def add_to_history(self, url, title):
        """Add page to history"""
        if url and title and title != "New Tab":
            self.history.insert(0, {'url': url, 'title': title, 'time': str(QTimer.currentTime())})
            if len(self.history) > 100:
                self.history = self.history[:100]
            self.save_data()
    
    def show_history(self):
        """Show browsing history"""
        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QListWidget, QPushButton
        
        dialog = QDialog(self)
        dialog.setWindowTitle("History")
        dialog.setGeometry(200, 200, 500, 400)
        layout = QVBoxLayout()
        
        list_widget = QListWidget()
        for item in self.history:
            list_widget.addItem(f"{item['title']} - {item['url']}")
        layout.addWidget(list_widget)
        
        def open_history_item():
            item = list_widget.currentItem()
            if item:
                text = item.text()
                url = text.split(" - ")[-1]
                self.add_new_tab(url, "History")
        
        open_btn = QPushButton("Open")
        open_btn.clicked.connect(open_history_item)
        layout.addWidget(open_btn)
        
        dialog.setLayout(layout)
        dialog.exec_()
    
    def clear_history(self):
        """Clear browsing history"""
        reply = QMessageBox.question(self, "Clear History", 
                                    "Are you sure you want to clear all history?",
                                    QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.history = []
            self.save_data()
            QMessageBox.information(self, "History", "History cleared!")
    
    def show_downloads(self):
        """Show downloads"""
        QMessageBox.information(self, "Downloads", "Download manager coming soon!")
    
    def show_settings(self):
        """Show settings"""
        QMessageBox.information(self, "Settings", "Settings panel coming soon!")
    
    def show_about(self):
        """Show about dialog"""
        QMessageBox.about(self, "About Techy Browser",
                         "Techy Browser v1.0\n\n"
                         "A Professional Web Browser\n"
                         "Built with Python and PyQt5\n\n"
                         "© 2024 Techy Browser")
    
    def show_shortcuts(self):
        """Show keyboard shortcuts"""
        shortcuts = """
        Keyboard Shortcuts:
        
        Ctrl+T - New Tab
        Ctrl+W - Close Tab
        Ctrl+Q - Exit
        Ctrl+D - Add Bookmark
        Ctrl+F - Find
        Ctrl+= - Zoom In
        Ctrl+- - Zoom Out
        Ctrl+0 - Reset Zoom
        Alt+Left - Back
        Alt+Right - Forward
        F5 - Refresh
        """
        QMessageBox.information(self, "Keyboard Shortcuts", shortcuts)
    
    def load_data(self):
        """Load bookmarks and history"""
        try:
            if os.path.exists('browser_data.json'):
                with open('browser_data.json', 'r') as f:
                    data = json.load(f)
                    self.bookmarks = data.get('bookmarks', [])
                    self.history = data.get('history', [])
        except:
            self.bookmarks = []
            self.history = []
    
    def save_data(self):
        """Save bookmarks and history"""
        try:
            with open('browser_data.json', 'w') as f:
                json.dump({
                    'bookmarks': self.bookmarks,
                    'history': self.history
                }, f)
        except:
            pass
    
    def closeEvent(self, event):
        """Handle window close"""
        self.save_data()
        event.accept()


def main():
    """Main entry point"""
    app = QApplication(sys.argv)
    app.setApplicationName("Techy Browser")
    app.setOrganizationName("Techy")
    
    # Set application style
    app.setStyle("Fusion")
    
    # Create and show browser
    browser = TechyBrowser()
    browser.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
