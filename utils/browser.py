#!/usr/bin/env python3
"""
Browser Manager

Manages Selenium WebDriver setup, configuration, and teardown.
Supports multiple browser types and configurations.
"""

import logging
import time
from typing import Dict, Any, Optional
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.edge.service import Service as EdgeService
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.common.desired_capabilities import DesiredCapabilities
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.firefox import GeckoDriverManager
from webdriver_manager.microsoft import EdgeChromiumDriverManager


class BrowserManager:
    """Manages browser instances and configurations."""
    
    def __init__(self, settings: Dict[str, Any]):
        """Initialize browser manager with settings."""
        self.logger = logging.getLogger(__name__)
        self.settings = settings
        self.driver: Optional[webdriver.Remote] = None
        self.browser_type = settings.get("browser", {}).get("type", "chrome")
        
    def get_driver(self, browser_type: Optional[str] = None) -> webdriver.Remote:
        """Get a configured WebDriver instance."""
        if browser_type:
            self.browser_type = browser_type
        
        if self.driver is None:
            self.driver = self._create_driver()
        
        return self.driver
    
    def _create_driver(self) -> webdriver.Remote:
        """Create a new WebDriver instance based on configuration."""
        try:
            if self.browser_type.lower() == "chrome":
                return self._create_chrome_driver()
            elif self.browser_type.lower() == "firefox":
                return self._create_firefox_driver()
            elif self.browser_type.lower() == "edge":
                return self._create_edge_driver()
            else:
                self.logger.warning(f"Unsupported browser type: {self.browser_type}, falling back to Chrome")
                return self._create_chrome_driver()
                
        except Exception as e:
            self.logger.error(f"Error creating {self.browser_type} driver: {e}")
            # Fallback to Chrome
            return self._create_chrome_driver()
    
    def _create_chrome_driver(self) -> webdriver.Chrome:
        """Create a Chrome WebDriver instance."""
        try:
            options = ChromeOptions()
            
            # Apply browser settings
            browser_settings = self.settings.get("browser", {})
            
            if browser_settings.get("headless", False):
                options.add_argument("--headless")
            
            # Set window size
            window_size = browser_settings.get("window_size", "1920x1080")
            options.add_argument(f"--window-size={window_size}")
            
            # Set user agent
            user_agent = browser_settings.get("user_agent")
            if user_agent:
                options.add_argument(f"--user-agent={user_agent}")
            
            # Additional Chrome options
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--disable-gpu")
            options.add_argument("--disable-extensions")
            options.add_argument("--disable-plugins")
            options.add_argument("--disable-images")  # Optional: disable images for faster loading
            
            # Performance options
            options.add_argument("--disable-javascript")  # Optional: disable JS if not needed
            options.add_argument("--disable-css")  # Optional: disable CSS if not needed
            
            # Create service with automatic driver management
            service = ChromeService(ChromeDriverManager().install())
            
            # Create driver
            driver = webdriver.Chrome(service=service, options=options)
            
            # Apply timeouts
            self._apply_timeouts(driver)
            
            self.logger.info("Chrome WebDriver created successfully")
            return driver
            
        except Exception as e:
            self.logger.error(f"Error creating Chrome driver: {e}")
            raise
    
    def _create_firefox_driver(self) -> webdriver.Firefox:
        """Create a Firefox WebDriver instance."""
        try:
            options = FirefoxOptions()
            
            # Apply browser settings
            browser_settings = self.settings.get("browser", {})
            
            if browser_settings.get("headless", False):
                options.add_argument("--headless")
            
            # Set window size
            window_size = browser_settings.get("window_size", "1920x1080")
            width, height = window_size.split("x")
            options.add_argument(f"--width={width}")
            options.add_argument(f"--height={height}")
            
            # Set user agent
            user_agent = browser_settings.get("user_agent")
            if user_agent:
                options.add_argument(f"--user-agent={user_agent}")
            
            # Additional Firefox options
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            
            # Create service with automatic driver management
            service = FirefoxService(GeckoDriverManager().install())
            
            # Create driver
            driver = webdriver.Firefox(service=service, options=options)
            
            # Apply timeouts
            self._apply_timeouts(driver)
            
            self.logger.info("Firefox WebDriver created successfully")
            return driver
            
        except Exception as e:
            self.logger.error(f"Error creating Firefox driver: {e}")
            raise
    
    def _create_edge_driver(self) -> webdriver.Edge:
        """Create an Edge WebDriver instance."""
        try:
            options = EdgeOptions()
            
            # Apply browser settings
            browser_settings = self.settings.get("browser", {})
            
            if browser_settings.get("headless", False):
                options.add_argument("--headless")
            
            # Set window size
            window_size = browser_settings.get("window_size", "1920x1080")
            options.add_argument(f"--window-size={window_size}")
            
            # Set user agent
            user_agent = browser_settings.get("user_agent")
            if user_agent:
                options.add_argument(f"--user-agent={user_agent}")
            
            # Additional Edge options
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--disable-gpu")
            options.add_argument("--disable-extensions")
            
            # Create service with automatic driver management
            service = EdgeService(EdgeChromiumDriverManager().install())
            
            # Create driver
            driver = webdriver.Edge(service=service, options=options)
            
            # Apply timeouts
            self._apply_timeouts(driver)
            
            self.logger.info("Edge WebDriver created successfully")
            return driver
            
        except Exception as e:
            self.logger.error(f"Error creating Edge driver: {e}")
            raise
    
    def _apply_timeouts(self, driver: webdriver.Remote):
        """Apply timeout settings to the driver."""
        try:
            timeouts = self.settings.get("timeouts", {})
            
            # Set page load timeout
            page_load_timeout = timeouts.get("page_load", 30)
            driver.set_page_load_timeout(page_load_timeout)
            
            # Set implicit wait timeout
            implicit_wait = timeouts.get("implicit_wait", 5)
            driver.implicitly_wait(implicit_wait)
            
            # Set script timeout
            script_timeout = timeouts.get("script_timeout", 30)
            driver.set_script_timeout(script_timeout)
            
            self.logger.info(f"Timeouts applied: page_load={page_load_timeout}s, "
                           f"implicit={implicit_wait}s, script={script_timeout}s")
            
        except Exception as e:
            self.logger.warning(f"Error applying timeouts: {e}")
    
    def quit_driver(self):
        """Quit the current WebDriver instance."""
        if self.driver:
            try:
                self.driver.quit()
                self.logger.info("WebDriver quit successfully")
            except Exception as e:
                self.logger.warning(f"Error quitting WebDriver: {e}")
            finally:
                self.driver = None
    
    def restart_driver(self, browser_type: Optional[str] = None):
        """Restart the WebDriver with optional new browser type."""
        self.quit_driver()
        time.sleep(1)  # Brief pause before restart
        self.get_driver(browser_type)
    
    def get_driver_info(self) -> Dict[str, Any]:
        """Get information about the current driver."""
        if not self.driver:
            return {"status": "no_driver"}
        
        try:
            info = {
                "browser_name": self.driver.name,
                "browser_version": self.driver.capabilities.get("browserVersion", "unknown"),
                "driver_version": self.driver.capabilities.get("chrome", {}).get("chromedriverVersion", "unknown"),
                "current_url": self.driver.current_url,
                "title": self.driver.title,
                "window_size": self.driver.get_window_size(),
                "window_position": self.driver.get_window_position()
            }
            return info
        except Exception as e:
            self.logger.warning(f"Error getting driver info: {e}")
            return {"status": "error", "message": str(e)}
    
    def take_screenshot(self, filename: str = None) -> Optional[str]:
        """Take a screenshot of the current page."""
        if not self.driver:
            self.logger.warning("No driver available for screenshot")
            return None
        
        try:
            if not filename:
                timestamp = time.strftime("%Y%m%d_%H%M%S")
                filename = f"screenshot_{timestamp}.png"
            
            # Ensure screenshots directory exists
            import os
            screenshots_dir = self.settings.get("screenshots", {}).get("directory", "./screenshots")
            os.makedirs(screenshots_dir, exist_ok=True)
            
            filepath = os.path.join(screenshots_dir, filename)
            self.driver.save_screenshot(filepath)
            
            self.logger.info(f"Screenshot saved: {filepath}")
            return filepath
            
        except Exception as e:
            self.logger.error(f"Error taking screenshot: {e}")
            return None
    
    def execute_script(self, script: str, *args):
        """Execute JavaScript on the current page."""
        if not self.driver:
            self.logger.warning("No driver available for script execution")
            return None
        
        try:
            result = self.driver.execute_script(script, *args)
            return result
        except Exception as e:
            self.logger.error(f"Error executing script: {e}")
            return None
    
    def wait_for_element(self, by: str, value: str, timeout: int = None) -> bool:
        """Wait for an element to be present on the page."""
        if not self.driver:
            return False
        
        try:
            if timeout is None:
                timeout = self.settings.get("timeouts", {}).get("element_wait", 10)
            
            from selenium.webdriver.support.ui import WebDriverWait
            from selenium.webdriver.support import expected_conditions as EC
            from selenium.webdriver.common.by import By
            
            # Convert string to By enum
            by_enum = getattr(By, by.upper(), By.CSS_SELECTOR)
            
            WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((by_enum, value))
            )
            return True
            
        except Exception as e:
            self.logger.warning(f"Element not found within timeout: {e}")
            return False


def create_browser_manager(settings: Dict[str, Any]) -> BrowserManager:
    """Factory function to create a browser manager."""
    return BrowserManager(settings)


if __name__ == "__main__":
    # Example usage
    settings = {
        "browser": {
            "type": "chrome",
            "headless": False,
            "window_size": "1920x1080"
        },
        "timeouts": {
            "page_load": 30,
            "element_wait": 10,
            "implicit_wait": 5,
            "script_timeout": 30
        }
    }
    
    manager = BrowserManager(settings)
    try:
        driver = manager.get_driver()
        print(f"Browser info: {manager.get_driver_info()}")
        driver.get("https://www.example.com")
        print(f"Page title: {driver.title}")
    finally:
        manager.quit_driver()
