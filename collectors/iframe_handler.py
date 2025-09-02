#!/usr/bin/env python3
"""
Iframe Handler

Helper module for handling iframe traversal during UI element collection.
"""

import logging
from typing import Dict, List, Any
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchFrameException, StaleElementReferenceException


class IframeHandler:
    """Handles iframe traversal and element collection from iframes."""
    
    def __init__(self):
        """Initialize the iframe handler."""
        self.logger = logging.getLogger(__name__)
    
    def collect_from_iframes(self, driver: webdriver.Remote, element_type: str, 
                           config: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Collect elements from all iframes on the page."""
        elements = []
        
        try:
            # Find all iframes
            iframes = driver.find_elements(By.TAG_NAME, "iframe")
            self.logger.info(f"Found {len(iframes)} iframes to process")
            
            for i, iframe in enumerate(iframes):
                try:
                    iframe_elements = self._collect_from_single_iframe(
                        driver, iframe, element_type, config, i
                    )
                    elements.extend(iframe_elements)
                except Exception as e:
                    self.logger.warning(f"Error processing iframe {i}: {e}")
                    continue
                    
        except Exception as e:
            self.logger.warning(f"Error finding iframes: {e}")
        
        return elements
    
    def _collect_from_single_iframe(self, driver: webdriver.Remote, iframe: webdriver.remote.webelement.WebElement,
                                  element_type: str, config: Dict[str, Any], 
                                  iframe_index: int) -> List[Dict[str, Any]]:
        """Collect elements from a single iframe."""
        elements = []
        
        try:
            # Switch to iframe
            driver.switch_to.frame(iframe)
            
            # Collect elements using the same logic as main page
            for selector in config['selectors']:
                try:
                    found_elements = driver.find_elements(By.CSS_SELECTOR, selector)
                    
                    for j, element in enumerate(found_elements[:self.config['collection_settings']['max_elements_per_type']]):
                        try:
                            element_data = self._extract_iframe_element_data(
                                element, element_type, config, 
                                f"{element_type}_iframe_{iframe_index}_{j+1}"
                            )
                            if element_data:
                                # Add iframe context
                                element_data["iframe_context"] = {
                                    "index": iframe_index,
                                    "src": iframe.get_attribute("src"),
                                    "id": iframe.get_attribute("id"),
                                    "name": iframe.get_attribute("name")
                                }
                                elements.append(element_data)
                        except Exception as e:
                            self.logger.warning(f"Error extracting iframe element data: {e}")
                            continue
                            
                except Exception as e:
                    self.logger.warning(f"Error finding elements in iframe with selector '{selector}': {e}")
                    continue
            
            # Recursively check for nested iframes
            nested_iframes = driver.find_elements(By.TAG_NAME, "iframe")
            for k, nested_iframe in enumerate(nested_iframes):
                try:
                    nested_elements = self._collect_from_single_iframe(
                        driver, nested_iframe, element_type, config, 
                        f"{iframe_index}_{k}"
                    )
                    elements.extend(nested_elements)
                except Exception as e:
                    self.logger.warning(f"Error processing nested iframe: {e}")
                    continue
                    
        except Exception as e:
            self.logger.warning(f"Error processing iframe {iframe_index}: {e}")
        finally:
            # Always return to default content
            try:
                driver.switch_to.default_content()
            except:
                pass
        
        return elements
    
    def _extract_iframe_element_data(self, element: webdriver.remote.webelement.WebElement,
                                   element_type: str, config: Dict[str, Any], 
                                   element_id: str) -> Dict[str, Any]:
        """Extract data from an element within an iframe."""
        # This is a simplified version - in practice, you'd want to reuse
        # the logic from the main collector
        try:
            element_data = {
                "id": element_id,
                "selector": self._get_element_selector(element),
                "visible": element.is_displayed(),
                "position": self._get_element_position(element)
            }
            
            # Extract text content
            if "text" in config['properties']:
                element_data["text"] = element.text.strip()
            
            # Extract attributes
            if "attributes" in config:
                element_data["attributes"] = {}
                for attr in config['attributes']:
                    try:
                        value = element.get_attribute(attr)
                        if value:
                            element_data["attributes"][attr] = value
                    except:
                        continue
            
            return element_data
            
        except Exception as e:
            self.logger.warning(f"Error extracting iframe element data: {e}")
            return {}
    
    def _get_element_selector(self, element: webdriver.remote.webelement.WebElement) -> str:
        """Generate a CSS selector for the element."""
        try:
            element_id = element.get_attribute("id")
            if element_id:
                return f"#{element_id}"
            
            tag_name = element.tag_name
            classes = element.get_attribute("class")
            if classes:
                return f"{tag_name}.{'.'.join(classes.split())}"
            
            return tag_name
        except:
            return "unknown"
    
    def _get_element_position(self, element: webdriver.remote.webelement.WebElement) -> Dict[str, int]:
        """Get element position and dimensions."""
        try:
            location = element.location
            size = element.size
            return {
                "x": location['x'],
                "y": location['y'],
                "width": size['width'],
                "height": size['height']
            }
        except:
            return {"x": 0, "y": 0, "width": 0, "height": 0}
    
    def get_iframe_info(self, driver: webdriver.Remote) -> List[Dict[str, Any]]:
        """Get information about all iframes on the page."""
        iframe_info = []
        
        try:
            iframes = driver.find_elements(By.TAG_NAME, "iframe")
            
            for i, iframe in enumerate(iframes):
                try:
                    info = {
                        "index": i,
                        "src": iframe.get_attribute("src"),
                        "id": iframe.get_attribute("id"),
                        "name": iframe.get_attribute("name"),
                        "width": iframe.get_attribute("width"),
                        "height": iframe.get_attribute("height"),
                        "visible": iframe.is_displayed()
                    }
                    iframe_info.append(info)
                except Exception as e:
                    self.logger.warning(f"Error getting iframe {i} info: {e}")
                    continue
                    
        except Exception as e:
            self.logger.warning(f"Error getting iframe information: {e}")
        
        return iframe_info
