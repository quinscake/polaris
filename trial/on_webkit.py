# runs one of Polaris's own tests in Safari's engine: on_webkit.py polaris-smoke-test.py index.html
import runpy, sys
from playwright.async_api import Playwright
Playwright.chromium=property(lambda self: self.webkit)
sys.argv=sys.argv[1:]; sys.path.insert(0,'.'); runpy.run_path(sys.argv[0],run_name='__main__')
