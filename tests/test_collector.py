"""
Test suite for UI element collection functionality.

This module tests the collection logic, iframe handling, and data extraction
capabilities of the UI collection tool.
"""

import pytest
import json
import tempfile
import os
from unittest.mock import Mock, patch, MagicMock
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Import the modules to test
from collectors.collector import UICollector
from collectors.iframe_handler import IframeHandler
from utils.browser import BrowserManager
from utils.logger import setup_logger


class TestUICollector:
    """Test the UI element collection functionality."""
    
    @pytest.fixture
    def sample_map_config(self):
        """Sample map configuration for testing."""
        return {
            "ui_elements": {
                "navigation": {
                    "selectors": ["nav", ".navbar", ".navigation"],
                    "attributes": ["class", "role", "aria-label"],
                    "properties": ["text", "links", "structure", "visible"]
                },
                "buttons": {
                    "selectors": ["button", ".btn", "[role='button']"],
                    "attributes": ["type", "class", "aria-label", "disabled"],
                    "properties": ["text", "enabled", "visible", "clickable"]
                },
                "forms": {
                    "selectors": ["form", ".form", "[role='form']"],
                    "attributes": ["action", "method", "class"],
                    "properties": ["fields", "validation", "submit_button"]
                },
                "inputs": {
                    "selectors": ["input", "textarea", "select", ".form-control"],
                    "attributes": ["type", "name", "placeholder", "required", "disabled"],
                    "properties": ["value", "enabled", "visible", "validation"]
                }
            },
            "collection_settings": {
                "timeout": 10,
                "scroll_pause": 1,
                "max_elements_per_type": 50,
                "iframe_handling": "recursive",
                "screenshot_on_error": True
            }
        }
    
    @pytest.fixture
    def sample_settings(self):
        """Sample settings configuration for testing."""
        return {
            "urls": {
                "legacy": "https://www.google.com",
                "modern": "https://www.google.com"
            },
            "timeouts": {
                "page_load": 30,
                "element_wait": 10,
                "implicit_wait": 5,
                "script_timeout": 30
            },
            "browser": {
                "headless": False,
                "window_size": "1920x1080",
                "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            },
            "logging": {
                "level": "INFO",
                "file": "./logs/ui_collection.log",
                "console": True
            }
        }
    
    @pytest.fixture
    def mock_webdriver(self):
        """Create a mock WebDriver for testing."""
        driver = Mock()
        
        # Mock WebElement with realistic properties
        mock_nav_element = Mock(spec=WebElement)
        mock_nav_element.text = "Main Navigation"
        mock_nav_element.get_attribute.side_effect = lambda attr: {
            "class": "main-nav",
            "role": "navigation",
            "aria-label": "Main navigation menu"
        }.get(attr)
        mock_nav_element.location = {"x": 0, "y": 0}
        mock_nav_element.size = {"width": 1200, "height": 60}
        mock_nav_element.is_displayed.return_value = True
        mock_nav_element.tag_name = "nav"
        
        mock_button_element = Mock(spec=WebElement)
        mock_button_element.text = "Submit"
        mock_button_element.get_attribute.side_effect = lambda attr: {
            "type": "submit",
            "class": "submit-btn",
            "aria-label": "Submit form",
            "disabled": "false"
        }.get(attr)
        mock_button_element.location = {"x": 100, "y": 200}
        mock_button_element.size = {"width": 100, "height": 40}
        mock_button_element.is_displayed.return_value = True
        mock_button_element.is_enabled.return_value = True
        mock_button_element.tag_name = "button"
        
        mock_form_element = Mock(spec=WebElement)
        mock_form_element.get_attribute.side_effect = lambda attr: {
            "action": "/submit",
            "method": "POST",
            "class": "contact-form"
        }.get(attr)
        mock_form_element.location = {"x": 50, "y": 150}
        mock_form_element.size = {"width": 400, "height": 300}
        mock_form_element.is_displayed.return_value = True
        mock_form_element.tag_name = "form"
        
        # Mock find_elements to return different elements based on selector
        def mock_find_elements(by, selector):
            if "nav" in selector or "navbar" in selector or "navigation" in selector:
                return [mock_nav_element]
            elif "button" in selector or "btn" in selector:
                return [mock_button_element]
            elif "form" in selector:
                return [mock_form_element]
            elif "input" in selector or "textarea" in selector or "select" in selector:
                return []
            else:
                return []
        
        driver.find_elements.side_effect = mock_find_elements
        
        # Mock other common methods
        driver.current_url = "https://test.example.com"
        driver.title = "Test Page"
        driver.execute_script.return_value = None
        driver.page_source = "<html><body><nav class='main-nav'>Navigation</nav><button class='submit-btn'>Submit</button></body></html>"
        
        return driver
    
    def test_collector_initialization(self, sample_map_config, sample_settings):
        """Test UICollector initialization."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as map_file:
            json.dump(sample_map_config, map_file)
            map_path = map_file.name
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as settings_file:
            json.dump(sample_settings, settings_file)
            settings_path = settings_file.name
        
        try:
            collector = UICollector(map_path, settings_path)
            
                    # Verify initialization
            assert collector is not None
            assert collector.config == sample_map_config
            assert collector.settings == sample_settings
            assert hasattr(collector, 'logger')

        
        
        finally:
            # Cleanup
            os.unlink(map_path)
            os.unlink(settings_path)
    
    def test_collect_elements_basic(self, sample_map_config, sample_settings, mock_webdriver):
        """Test basic element collection functionality."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as map_file:
            json.dump(sample_map_config, map_file)
            map_path = map_file.name
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as settings_file:
            json.dump(sample_settings, settings_file)
            settings_path = settings_file.name
        
        try:
            collector = UICollector(map_path, settings_path)
            
            # Mock browser manager
            with patch('collectors.collector.BrowserManager') as mock_browser_manager:
                mock_browser_manager.return_value.get_driver.return_value = mock_webdriver
                
                # Collect elements
                result = collector.collect_elements("https://test.example.com", "test")
                
                # Verify result structure
                assert result is not None
                assert "metadata" in result
                assert "ui_elements" in result
                assert "navigation" in result["ui_elements"]
                assert "buttons" in result["ui_elements"]
                assert "forms" in result["ui_elements"]
                
                # Verify metadata
                assert result["metadata"]["url"] == "https://test.example.com"
                assert result["metadata"]["version"] == "1.0.0"
                assert "timestamp" in result["metadata"]
                
                # Verify collected elements
                nav_elements = result["ui_elements"]["navigation"]
                assert len(nav_elements) == 1
                assert nav_elements[0]["text"] == "Main Navigation"
                assert nav_elements[0]["attributes"]["class"] == "main-nav"
                
                button_elements = result["ui_elements"]["buttons"]
                assert len(button_elements) == 1
                assert button_elements[0]["text"] == "Submit"
                assert button_elements[0]["attributes"]["type"] == "submit"
        
        finally:
            # Cleanup
            os.unlink(map_path)
            os.unlink(settings_path)
    
    def test_collect_element_type_specific(self, sample_map_config, sample_settings, mock_webdriver):
        """Test collection of specific element types."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as map_file:
            json.dump(sample_map_config, map_file)
            map_path = map_file.name
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as settings_file:
            json.dump(sample_settings, settings_file)
            settings_path = settings_file.name
        
        try:
            collector = UICollector(map_path, settings_path)
            
            with patch('collectors.collector.BrowserManager') as mock_browser_manager:
                mock_browser_manager.return_value.get_driver.return_value = mock_webdriver
                
                # Test navigation collection
                nav_elements = collector._collect_element_type("navigation", mock_webdriver)
                assert len(nav_elements) == 1
                assert nav_elements[0]["type"] == "navigation"
                assert nav_elements[0]["text"] == "Main Navigation"
                
                # Test button collection
                button_elements = collector._collect_element_type("buttons", mock_webdriver)
                assert len(button_elements) == 1
                assert button_elements[0]["type"] == "buttons"
                assert button_elements[0]["text"] == "Submit"
                
                # Test form collection
                form_elements = collector._collect_element_type("forms", mock_webdriver)
                assert len(form_elements) == 1
                assert form_elements[0]["type"] == "forms"
                assert form_elements[0]["attributes"]["action"] == "/submit"
        
        finally:
            # Cleanup
            os.unlink(map_path)
            os.unlink(settings_path)
    
    def test_element_data_extraction(self, sample_map_config, sample_settings):
        """Test extraction of element data and properties."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as map_file:
            json.dump(sample_map_config, map_file)
            map_path = map_file.name
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as settings_file:
            json.dump(sample_settings, settings_file)
            settings_path = settings_file.name
        
        try:
            collector = UICollector(map_path, settings_path)
            
            # Create mock element
            mock_element = Mock(spec=WebElement)
            mock_element.text = "Test Button"
            mock_element.get_attribute.side_effect = lambda attr: {
                "type": "button",
                "class": "test-btn",
                "aria-label": "Test button",
                "disabled": "false"
            }.get(attr)
            mock_element.location = {"x": 100, "y": 200}
            mock_element.size = {"width": 120, "height": 40}
            mock_element.is_displayed.return_value = True
            mock_element.is_enabled.return_value = True
            mock_element.tag_name = "button"
            
            # Extract element data
            element_data = collector._extract_element_data(
                mock_element, "buttons", 1, mock_webdriver
            )
            
            # Verify extracted data
            assert element_data["id"] == "buttons_1"
            assert element_data["type"] == "buttons"
            assert element_data["text"] == "Test Button"
            assert element_data["attributes"]["type"] == "button"
            assert element_data["attributes"]["class"] == "test-btn"
            assert element_data["position"]["x"] == 100
            assert element_data["position"]["y"] == 200
            assert element_data["position"]["width"] == 120
            assert element_data["position"]["height"] == 40
            assert element_data["visible"] is True
            assert element_data["enabled"] is True
        
        finally:
            # Cleanup
            os.unlink(map_path)
            os.unlink(settings_path)
    
    def test_type_specific_properties_extraction(self, sample_map_config, sample_settings):
        """Test extraction of type-specific properties."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as map_file:
            json.dump(sample_map_config, map_file)
            map_path = map_file.name
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as settings_file:
            json.dump(sample_settings, settings_file)
            settings_path = settings_file.name
        
        try:
            collector = UICollector(map_path, settings_path)
            
            # Test navigation properties
            mock_nav_element = Mock(spec=WebElement)
            mock_nav_element.find_elements.return_value = [
                Mock(text="Home", get_attribute=lambda attr: "/home" if attr == "href" else None),
                Mock(text="Products", get_attribute=lambda attr: "/products" if attr == "href" else None)
            ]
            
            nav_props = collector._extract_type_specific_properties("navigation", mock_nav_element)
            assert "links" in nav_props
            assert len(nav_props["links"]) == 2
            assert nav_props["links"][0]["text"] == "Home"
            assert nav_props["links"][0]["href"] == "/home"
            
            # Test button properties
            mock_button_element = Mock(spec=WebElement)
            mock_button_element.is_enabled.return_value = True
            mock_button_element.is_displayed.return_value = True
            
            button_props = collector._extract_type_specific_properties("buttons", mock_button_element)
            assert "enabled" in button_props
            assert "visible" in button_props
            assert "clickable" in button_props
            assert button_props["enabled"] is True
            assert button_props["visible"] is True
            assert button_props["clickable"] is True
        
        finally:
            # Cleanup
            os.unlink(map_path)
            os.unlink(settings_path)
    
    def test_element_selector_generation(self, sample_map_config, sample_settings):
        """Test generation of unique element selectors."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as map_file:
            json.dump(sample_map_config, map_file)
            map_path = map_file.name
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as settings_file:
            json.dump(sample_settings, settings_file)
            settings_path = settings_file.name
        
        try:
            collector = UICollector(map_path, settings_path)
            
            # Test selector generation for different element types
            mock_element = Mock(spec=WebElement)
            mock_element.tag_name = "button"
            mock_element.get_attribute.return_value = "submit-btn"
            
            selector = collector._get_element_selector(mock_element)
            assert selector == "button.submit-btn"
            
            # Test with element without class
            mock_element.get_attribute.return_value = None
            selector = collector._get_element_selector(mock_element)
            assert selector == "button"
            
            # Test with element with ID
            mock_element.get_attribute.side_effect = lambda attr: "btn-1" if attr == "id" else None
            selector = collector._get_element_selector(mock_element)
            assert selector == "button#btn-1"
        
        finally:
            # Cleanup
            os.unlink(map_path)
            os.unlink(settings_path)
    
    def test_element_position_extraction(self, sample_map_config, sample_settings):
        """Test extraction of element position and size."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as map_file:
            json.dump(sample_map_config, map_file)
            map_path = map_file.name
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as settings_file:
            json.dump(sample_settings, settings_file)
            settings_path = settings_file.name
        
        try:
            collector = UICollector(map_path, settings_path)
            
            # Create mock element with position
            mock_element = Mock(spec=WebElement)
            mock_element.location = {"x": 150, "y": 250}
            mock_element.size = {"width": 200, "height": 50}
            
            # Extract position
            position = collector._get_element_position(mock_element)
            
            # Verify position data
            assert position["x"] == 150
            assert position["y"] == 250
            assert position["width"] == 200
            assert position["height"] == 50
        
        finally:
            # Cleanup
            os.unlink(map_path)
            os.unlink(settings_path)
    
    def test_collection_with_empty_page(self, sample_map_config, sample_settings, mock_webdriver):
        """Test collection from a page with no matching elements."""
        # Modify mock to return no elements
        mock_webdriver.find_elements.return_value = []
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as map_file:
            json.dump(sample_map_config, map_file)
            map_path = map_file.name
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as settings_file:
            json.dump(sample_settings, settings_file)
            settings_path = settings_file.name
        
        try:
            collector = UICollector(map_path, settings_path)
            
            with patch('collectors.collector.BrowserManager') as mock_browser_manager:
                mock_browser_manager.return_value.get_driver.return_value = mock_webdriver
                
                # Collect elements from empty page
                result = collector.collect_elements("https://empty.example.com", "empty")
                
                # Should still return valid structure
                assert result is not None
                assert "ui_elements" in result
                assert "navigation" in result["ui_elements"]
                assert "buttons" in result["ui_elements"]
                assert "forms" in result["ui_elements"]
                
                # But all should be empty
                assert len(result["ui_elements"]["navigation"]) == 0
                assert len(result["ui_elements"]["buttons"]) == 0
                assert len(result["ui_elements"]["forms"]) == 0
        
        finally:
            # Cleanup
            os.unlink(map_path)
            os.unlink(settings_path)
    
    def test_collection_error_handling(self, sample_map_config, sample_settings):
        """Test error handling during collection."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as map_file:
            json.dump(sample_map_config, map_file)
            map_path = map_file.name
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as settings_file:
            json.dump(sample_settings, settings_file)
            settings_path = settings_file.name
        
        try:
            collector = UICollector(map_path, settings_path)
            
            # Test with invalid URL
            with pytest.raises(Exception):
                collector.collect_elements("invalid-url", "test")
        
        finally:
            # Cleanup
            os.unlink(map_path)
            os.unlink(settings_path)
    
    def test_collection_output_saving(self, sample_map_config, sample_settings, mock_webdriver):
        """Test saving of collection output to file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as map_file:
            json.dump(sample_map_config, map_file)
            map_path = map_file.name
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as settings_file:
            json.dump(sample_settings, settings_file)
            settings_path = settings_file.name
        
        try:
            collector = UICollector(map_path, settings_path)
            
            with patch('collectors.collector.BrowserManager') as mock_browser_manager:
                mock_browser_manager.return_value.get_driver.return_value = mock_webdriver
                
                # Collect elements
                result = collector.collect_elements("https://test.example.com", "test")
                
                # Create temporary output file
                with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as output_file:
                    output_path = output_file.name
                
                try:
                    # Save output
                    collector._save_output(result, output_path)
                    
                    # Verify file was created
                    assert os.path.exists(output_path)
                    
                    # Verify file contains valid JSON
                    with open(output_path, 'r') as f:
                        saved_data = json.load(f)
                    
                    # Verify saved data matches original
                    assert saved_data["metadata"]["url"] == result["metadata"]["url"]
                    assert "ui_elements" in saved_data
                
                finally:
                    # Cleanup output file
                    if os.path.exists(output_path):
                        os.unlink(output_path)
        
        finally:
            # Cleanup
            os.unlink(map_path)
            os.unlink(settings_path)


class TestIframeHandler:
    """Test the iframe handling functionality."""
    
    @pytest.fixture
    def sample_iframe_config(self):
        """Sample iframe configuration for testing."""
        return {
            "iframe_handling": "recursive",
            "max_iframe_depth": 3,
            "timeout": 5
        }
    
    def test_iframe_handler_initialization(self, sample_iframe_config):
        """Test IframeHandler initialization."""
        handler = IframeHandler(sample_iframe_config)
        assert handler is not None
        assert handler.config == sample_iframe_config
        assert handler.max_depth == 3
        assert handler.timeout == 5
    
    def test_iframe_detection(self, sample_iframe_config):
        """Test iframe detection functionality."""
        handler = IframeHandler(sample_iframe_config)
        
        # Create mock driver with iframes
        mock_driver = Mock()
        mock_iframe1 = Mock()
        mock_iframe1.get_attribute.return_value = "iframe1"
        mock_iframe2 = Mock()
        mock_iframe2.get_attribute.return_value = "iframe2"
        
        mock_driver.find_elements.return_value = [mock_iframe1, mock_iframe2]
        
        # Get iframe info
        iframe_info = handler.get_iframe_info(mock_driver)
        
        # Verify iframe detection
        assert len(iframe_info) == 2
        assert iframe_info[0]["id"] == "iframe1"
        assert iframe_info[1]["id"] == "iframe2"
    
    def test_iframe_element_collection(self, sample_iframe_config):
        """Test element collection from iframes."""
        handler = IframeHandler(sample_iframe_config)
        
        # Create mock iframe with elements
        mock_iframe = Mock()
        mock_iframe.get_attribute.return_value = "test-iframe"
        
        mock_element = Mock(spec=WebElement)
        mock_element.text = "Iframe Element"
        mock_element.get_attribute.return_value = "iframe-btn"
        mock_element.location = {"x": 10, "y": 10}
        mock_element.size = {"width": 100, "height": 30}
        mock_element.is_displayed.return_value = True
        mock_element.tag_name = "button"
        
        mock_driver = Mock()
        mock_driver.find_elements.return_value = [mock_element]
        mock_driver.current_url = "https://iframe.example.com"
        
        # Collect elements from iframe
        elements = handler._collect_from_single_iframe(mock_iframe, mock_driver, "buttons")
        
        # Verify iframe element collection
        assert len(elements) == 1
        assert elements[0]["text"] == "Iframe Element"
        assert elements[0]["iframe_id"] == "test-iframe"
        assert elements[0]["iframe_url"] == "https://iframe.example.com"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
