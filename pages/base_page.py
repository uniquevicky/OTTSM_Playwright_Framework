class BasePage:
    def __init__(self, page):
        self.page = page

    def open_url(self, url):
        self.page.goto(url, wait_until="domcontentloaded")

    def get_page_title(self):
        return self.page.title()

    def take_screenshot(self, path):
        self.page.screenshot(path=path, full_page=True)
