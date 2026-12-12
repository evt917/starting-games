import sys
from PyQt6.QtCore import QUrl, Qt
from PyQt6.QtGui import QContextMenuEvent
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QLineEdit,
    QTabWidget,
    QToolButton,
    QToolBar,
    QStatusBar,
)
from PyQt6.QtWebEngineCore import QWebEnginePage, QWebEngineProfile
from PyQt6.QtWebEngineWidgets import QWebEngineView


class BrowserPage(QWebEnginePage):

    def __init__(self, browser_view, create_tab, parent=None):
        super().__init__(parent)
        self.browser_view = browser_view
        self.create_tab = create_tab

    def acceptNavigationRequest(self, url, navigation_type, is_main_frame):
        return True

    def createWindow(self, window_type):
        new_browser = self.create_tab()
        return new_browser.page()

    def javaScriptConsoleMessage(self, level, message, line_number, source_id):
        # Suppress nonfatal errors - only show critical messages if needed
        pass


class BrowserView(QWebEngineView):

    def contextMenuEvent(self, event: QContextMenuEvent):
        menu = self.page().createStandardContextMenu()
        menu.exec(event.globalPos())


class BrowserMainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("PyQt6 Browser")
        self.resize(1200, 800)

        profile = QWebEngineProfile.defaultProfile()
        profile.setHttpUserAgent(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/127.0.0.0 Safari/537.36"
        )

        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.currentChanged.connect(self.tab_changed)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.setCentralWidget(self.tabs)

        self.new_tab_button = QToolButton()
        self.new_tab_button.setText("+")
        self.new_tab_button.setToolTip("New tab")
        self.new_tab_button.clicked.connect(self.create_tab)
        self.tabs.setCornerWidget(
            self.new_tab_button,
            Qt.Corner.TopRightCorner,
        )

        self.toolbar = QToolBar("Navigation")
        self.addToolBar(self.toolbar)

        self.back_btn = self.toolbar.addAction("◀")
        self.back_btn.triggered.connect(lambda: self.current_browser().back())

        self.forward_btn = self.toolbar.addAction("▶")
        self.forward_btn.triggered.connect(lambda: self.current_browser().forward())

        self.reload_btn = self.toolbar.addAction("🔄")
        self.reload_btn.triggered.connect(lambda: self.current_browser().reload())

        self.home_btn = self.toolbar.addAction("🏠")
        self.home_btn.triggered.connect(self.navigate_home)

        self.toolbar.addSeparator()

        self.url_bar = QLineEdit()
        self.url_bar.returnPressed.connect(self.navigate_to_url)
        self.toolbar.addWidget(self.url_bar)

        self.status = QStatusBar()
        self.setStatusBar(self.status)

        self.create_tab("https://google.com")

    def navigate_home(self):
        self.current_browser().setUrl(QUrl("https://google.com"))

    def navigate_to_url(self):
        text = self.url_bar.text().strip()

        if not text:
            return

        if not text.startswith(("http://", "https://", "file://")):
            text = "https://" + text

        qurl = QUrl(text)
        browser = self.current_browser()
        browser.stop()
        browser.load(qurl)

    def update_url_bar(self, qurl):
        self.url_bar.setText(qurl.toString())

    def current_browser(self):
        return self.tabs.currentWidget()

    def create_tab(self, url=None):
        browser = BrowserView()
        browser.setPage(BrowserPage(browser, self.create_tab, browser))
        browser.urlChanged.connect(self.update_url_bar)
        browser.loadStarted.connect(
            lambda: self.status.showMessage("Loading...")
        )
        browser.loadFinished.connect(
            lambda success: self.status.showMessage("Ready", 3000)
        )
        browser.titleChanged.connect(
            lambda title: self.tabs.setTabText(self.tabs.indexOf(browser), title or "New tab")
        )
        index = self.tabs.addTab(browser, "New tab")
        self.tabs.setCurrentIndex(index)
        if url:
            browser.setUrl(QUrl(url))
        return browser

    def tab_changed(self, index):
        if index >= 0:
            self.update_url_bar(self.tabs.widget(index).url())

    def close_tab(self, index):
        if self.tabs.count() == 1:
            return
        browser = self.tabs.widget(index)
        self.tabs.removeTab(index)
        browser.deleteLater()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = BrowserMainWindow()
    window.show()
    sys.exit(app.exec())
