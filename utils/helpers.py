#!/usr/bin/env python3
"""
Common Utilities

Provides common utility functions for UI automation including waits, scrolling,
element interactions, and other helper functions.
"""

import time
import logging
from typing import Optional, List, Dict, Any, Union
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import TimeoutException, NoSuchElementException, StaleElementReferenceException


def wait_for_page_load(driver: webdriver.Remote, timeout: int = 30) -> bool:
    """
    Wait for the page to fully load.
    
    Args:
        driver: WebDriver instance
        timeout: Maximum time to wait in seconds
    
    Returns:
        True if page loaded successfully, False otherwise
    """
    try:
        # Wait for document ready state
        WebDriverWait(driver, timeout).until(
            lambda d: d.execute_script("return document.readyState") == "complete"
        )
        
        # Wait for jQuery to finish (if present)
        try:
            WebDriverWait(driver, 5).until(
                lambda d: d.execute_script("return jQuery.active == 0")
            )
        except:
            pass  # jQuery not present or already finished
        
        return True
        
    except TimeoutException:
        logging.warning(f"Page load timeout after {timeout} seconds")
        return False
    except Exception as e:
        logging.warning(f"Error waiting for page load: {e}")
        return False


def wait_for_element(driver: webdriver.Remote, by: str, value: str, 
                    timeout: int = 10, condition: str = "presence") -> Optional[webdriver.remote.webelement.WebElement]:
    """
    Wait for an element to meet a specific condition.
    
    Args:
        driver: WebDriver instance
        by: Locator strategy (id, name, class_name, tag_name, link_text, partial_link_text, css_selector, xpath)
        value: Locator value
        timeout: Maximum time to wait in seconds
        condition: Condition to wait for (presence, visibility, clickable, etc.)
    
    Returns:
        WebElement if found and condition met, None otherwise
    """
    try:
        # Convert string to By enum
        by_enum = getattr(By, by.upper(), By.CSS_SELECTOR)
        
        # Define conditions
        conditions = {
            "presence": EC.presence_of_element_located((by_enum, value)),
            "visibility": EC.visibility_of_element_located((by_enum, value)),
            "clickable": EC.element_to_be_clickable((by_enum, value)),
            "selected": EC.element_located_to_be_selected((by_enum, value)),
            "frame": EC.frame_to_be_available_and_switch_to_it((by_enum, value))
        }
        
        wait_condition = conditions.get(condition, EC.presence_of_element_located((by_enum, value)))
        
        element = WebDriverWait(driver, timeout).until(wait_condition)
        return element
        
    except TimeoutException:
        logging.warning(f"Element {by}={value} not found within {timeout}s timeout")
        return None
    except Exception as e:
        logging.warning(f"Error waiting for element {by}={value}: {e}")
        return None


def wait_for_elements(driver: webdriver.Remote, by: str, value: str, 
                     timeout: int = 10, min_count: int = 1) -> List[webdriver.remote.webelement.WebElement]:
    """
    Wait for multiple elements to be present.
    
    Args:
        driver: WebDriver instance
        by: Locator strategy
        value: Locator value
        timeout: Maximum time to wait in seconds
        min_count: Minimum number of elements expected
    
    Returns:
        List of WebElements found
    """
    try:
        by_enum = getattr(By, by.upper(), By.CSS_SELECTOR)
        
        def elements_present(d):
            elements = d.find_elements(by_enum, value)
            return len(elements) >= min_count
        
        WebDriverWait(driver, timeout).until(elements_present)
        
        return driver.find_elements(by_enum, value)
        
    except TimeoutException:
        logging.warning(f"Expected {min_count} elements {by}={value} not found within {timeout}s timeout")
        return []
    except Exception as e:
        logging.warning(f"Error waiting for elements {by}={value}: {e}")
        return []


def scroll_page(driver: webdriver.Remote, pause_time: float = 1.0, 
                scroll_pause: float = 0.5, max_scrolls: int = 10) -> None:
    """
    Scroll the page to load all content.
    
    Args:
        driver: WebDriver instance
        pause_time: Time to pause after scrolling to bottom
        scroll_pause: Time to pause between scrolls
        max_scrolls: Maximum number of scroll operations
    """
    try:
        # Get initial page height
        last_height = driver.execute_script("return document.body.scrollHeight")
        scroll_count = 0
        
        while scroll_count < max_scrolls:
            # Scroll to bottom
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            
            # Wait for content to load
            time.sleep(scroll_pause)
            
            # Calculate new scroll height
            new_height = driver.execute_script("return document.body.scrollHeight")
            
            # If height is the same, we've reached the bottom
            if new_height == last_height:
                break
            
            last_height = new_height
            scroll_count += 1
        
        # Pause at the end
        time.sleep(pause_time)
        
        # Scroll back to top
        driver.execute_script("window.scrollTo(0, 0);")
        time.sleep(scroll_pause)
        
    except Exception as e:
        logging.warning(f"Error during page scrolling: {e}")


def scroll_to_element(driver: webdriver.Remote, element: webdriver.remote.webelement.WebElement, 
                     offset: int = 0) -> None:
    """
    Scroll to a specific element.
    
    Args:
        driver: WebDriver instance
        element: Element to scroll to
        offset: Additional offset from element position
    """
    try:
        # Get element position
        location = element.location_once_scrolled_into_view
        
        # Scroll to element with offset
        driver.execute_script(
            f"window.scrollTo(0, {location['y'] - offset});"
        )
        
        time.sleep(0.5)  # Brief pause for scroll to complete
        
    except Exception as e:
        logging.warning(f"Error scrolling to element: {e}")


def is_element_visible(element: webdriver.remote.webelement.WebElement) -> bool:
    """
    Check if an element is visible on the page.
    
    Args:
        element: WebElement to check
    
    Returns:
        True if element is visible, False otherwise
    """
    try:
        return element.is_displayed() and element.size['width'] > 0 and element.size['height'] > 0
    except:
        return False


def is_element_clickable(element: webdriver.remote.webelement.WebElement) -> bool:
    """
    Check if an element is clickable.
    
    Args:
        element: WebElement to check
    
    Returns:
        True if element is clickable, False otherwise
    """
    try:
        return (element.is_displayed() and 
                element.is_enabled() and 
                element.size['width'] > 0 and 
                element.size['height'] > 0)
    except:
        return False


def safe_click(driver: webdriver.Remote, element: webdriver.remote.webelement.WebElement, 
               timeout: int = 5) -> bool:
    """
    Safely click an element with retry logic.
    
    Args:
        driver: WebDriver instance
        element: Element to click
        timeout: Maximum time to wait for click to succeed
    
    Returns:
        True if click successful, False otherwise
    """
    try:
        # Wait for element to be clickable
        if not wait_for_element(driver, "css", element.tag_name, timeout, "clickable"):
            return False
        
        # Scroll to element if needed
        scroll_to_element(driver, element)
        
        # Try to click
        element.click()
        return True
        
    except Exception as e:
        logging.warning(f"Error clicking element: {e}")
        
        # Try JavaScript click as fallback
        try:
            driver.execute_script("arguments[0].click();", element)
            return True
        except:
            return False


def safe_send_keys(element: webdriver.remote.webelement.WebElement, text: str, 
                  clear_first: bool = True) -> bool:
    """
    Safely send keys to an element.
    
    Args:
        element: Element to send keys to
        text: Text to send
        clear_first: Whether to clear the element first
    
    Returns:
        True if successful, False otherwise
    """
    try:
        if clear_first:
            element.clear()
        
        element.send_keys(text)
        return True
        
    except Exception as e:
        logging.warning(f"Error sending keys to element: {e}")
        return False


def get_element_text(element: webdriver.remote.webelement.WebElement, 
                    include_children: bool = False) -> str:
    """
    Get text content from an element.
    
    Args:
        element: Element to get text from
        include_children: Whether to include text from child elements
    
    Returns:
        Text content as string
    """
    try:
        if include_children:
            return element.text.strip()
        else:
            return element.get_attribute("textContent").strip()
    except:
        return ""


def get_element_attributes(element: webdriver.remote.webelement.WebElement, 
                          attributes: List[str] = None) -> Dict[str, str]:
    """
    Get multiple attributes from an element.
    
    Args:
        element: Element to get attributes from
        attributes: List of attribute names to retrieve (None for all common ones)
    
    Returns:
        Dictionary of attribute names and values
    """
    if attributes is None:
        attributes = ["id", "class", "name", "type", "value", "href", "src", "alt", "title"]
    
    result = {}
    for attr in attributes:
        try:
            value = element.get_attribute(attr)
            if value is not None:
                result[attr] = value
        except:
            continue
    
    return result


def wait_for_ajax(driver: webdriver.Remote, timeout: int = 10) -> bool:
    """
    Wait for AJAX requests to complete.
    
    Args:
        driver: WebDriver instance
        timeout: Maximum time to wait in seconds
    
    Returns:
        True if AJAX completed, False otherwise
    """
    try:
        # Wait for jQuery to finish
        WebDriverWait(driver, timeout).until(
            lambda d: d.execute_script("return jQuery.active == 0")
        )
        return True
    except:
        # jQuery not present or already finished
        return True


def wait_for_page_title(driver: webdriver.Remote, title: str, timeout: int = 10) -> bool:
    """
    Wait for page title to match expected value.
    
    Args:
        driver: WebDriver instance
        title: Expected page title
        timeout: Maximum time to wait in seconds
    
    Returns:
        True if title matches, False otherwise
    """
    try:
        WebDriverWait(driver, timeout).until(
            lambda d: title in d.title
        )
        return True
    except TimeoutException:
        return False


def wait_for_url_change(driver: webdriver.Remote, current_url: str, timeout: int = 10) -> bool:
    """
    Wait for URL to change from current value.
    
    Args:
        driver: WebDriver instance
        current_url: Current URL to wait for change from
        timeout: Maximum time to wait in seconds
    
    Returns:
        True if URL changed, False otherwise
    """
    try:
        WebDriverWait(driver, timeout).until(
            lambda d: d.current_url != current_url
        )
        return True
    except TimeoutException:
        return False


def take_screenshot(driver: webdriver.Remote, filename: str = None) -> Optional[str]:
    """
    Take a screenshot of the current page.
    
    Args:
        driver: WebDriver instance
        filename: Optional filename for screenshot
    
    Returns:
        Filepath of saved screenshot, or None if failed
    """
    try:
        if not filename:
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            filename = f"screenshot_{timestamp}.png"
        
        # Ensure screenshots directory exists
        import os
        screenshots_dir = "./screenshots"
        os.makedirs(screenshots_dir, exist_ok=True)
        
        filepath = os.path.join(screenshots_dir, filename)
        driver.save_screenshot(filepath)
        
        logging.info(f"Screenshot saved: {filepath}")
        return filepath
        
    except Exception as e:
        logging.error(f"Error taking screenshot: {e}")
        return None


def highlight_element(driver: webdriver.Remote, element: webdriver.remote.webelement.WebElement, 
                     color: str = "#ff0000", duration: float = 2.0) -> None:
    """
    Temporarily highlight an element for debugging.
    
    Args:
        driver: WebDriver instance
        element: Element to highlight
        color: Highlight color (hex)
        duration: How long to keep highlight visible
    """
    try:
        # Store original style
        original_style = element.get_attribute("style") or ""
        
        # Apply highlight
        driver.execute_script(
            f"arguments[0].style.border='3px solid {color}'; "
            f"arguments[0].style.backgroundColor='{color}20';", 
            element
        )
        
        # Wait and restore
        time.sleep(duration)
        driver.execute_script(
            f"arguments[0].style='{original_style}'", 
            element
        )
        
    except Exception as e:
        logging.warning(f"Error highlighting element: {e}")


def get_page_info(driver: webdriver.Remote) -> Dict[str, Any]:
    """
    Get comprehensive information about the current page.
    
    Args:
        driver: WebDriver instance
    
    Returns:
        Dictionary containing page information
    """
    try:
        info = {
            "url": driver.current_url,
            "title": driver.title,
            "window_size": driver.get_window_size(),
            "page_source_length": len(driver.page_source),
            "cookies": len(driver.get_cookies()),
            "local_storage": driver.execute_script("return Object.keys(localStorage).length"),
            "session_storage": driver.execute_script("return Object.keys(sessionStorage).length")
        }
        
        # Get meta information
        meta_tags = driver.find_elements(By.TAG_NAME, "meta")
        meta_info = {}
        for meta in meta_tags:
            name = meta.get_attribute("name") or meta.get_attribute("property")
            content = meta.get_attribute("content")
            if name and content:
                meta_info[name] = content
        
        info["meta_tags"] = meta_info
        
        return info
        
    except Exception as e:
        logging.warning(f"Error getting page info: {e}")
        return {}


if __name__ == "__main__":
    # Example usage
    print("Helper utilities module - import and use in other modules")
