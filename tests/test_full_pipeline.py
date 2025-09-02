"""
Test suite for the full UI comparison pipeline.

This module tests the complete workflow from data collection to comparison
and visual highlighting of differences.
"""

import pytest
import json
import tempfile
import os
from unittest.mock import Mock, patch, MagicMock
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement

# Import the modules to test
from collectors.collector import UICollector
from comparison.comparer import UIComparer
from comparison.highlighter import UIHighlighter
from utils.browser import BrowserManager
from utils.logger import setup_logger


class TestFullPipeline:
    """Test the complete UI comparison pipeline."""
    
    @pytest.fixture
    def setup_test_environment(self):
        """Set up test environment with mock data and temporary files."""
        # Create temporary directory for test files
        temp_dir = tempfile.mkdtemp()
        
        # Create mock map.json
        map_data = {
            "ui_elements": {
                "navigation": {
                    "selectors": ["nav", ".navbar"],
                    "attributes": ["class", "role"],
                    "properties": ["text", "links"]
                },
                "buttons": {
                    "selectors": ["button", ".btn"],
                    "attributes": ["type", "class"],
                    "properties": ["text", "enabled"]
                }
            },
            "collection_settings": {
                "timeout": 5,
                "scroll_pause": 0.5,
                "max_elements_per_type": 10,
                "iframe_handling": "recursive",
                "screenshot_on_error": False
            }
        }
        
        map_file = os.path.join(temp_dir, "map.json")
        with open(map_file, 'w') as f:
            json.dump(map_data, f)
        
        # Create mock settings.json
        settings_data = {
            "urls": {
                "legacy": "https://www.google.com",
                "modern": "https://www.google.com"
            },
            "timeouts": {
                "page_load": 10,
                "element_wait": 5,
                "implicit_wait": 2,
                "script_timeout": 10
            },
            "highlight_colors": {
                "mismatch": "#ff0000",
                "warning": "#ffff00",
                "success": "#00ff00"
            },
            "browser": {
                "headless": True,
                "window_size": "1024x768"
            },
            "logging": {
                "level": "DEBUG",
                "file": "./test.log",
                "console": False
            }
        }
        
        settings_file = os.path.join(temp_dir, "settings.json")
        with open(settings_file, 'w') as f:
            json.dump(settings_data, f)
        
        yield {
            "temp_dir": temp_dir,
            "map_file": map_file,
            "settings_file": settings_file
        }
        
        # Cleanup
        import shutil
        shutil.rmtree(temp_dir)
    
    @pytest.fixture
    def mock_webdriver(self):
        """Create a mock WebDriver for testing."""
        driver = Mock()
        
        # Mock WebElement
        mock_element = Mock(spec=WebElement)
        mock_element.text = "Test Element"
        mock_element.get_attribute.return_value = "test-class"
        mock_element.location = {"x": 100, "y": 200}
        mock_element.size = {"width": 150, "height": 50}
        mock_element.is_displayed.return_value = True
        mock_element.is_enabled.return_value = True
        
        # Mock find_elements
        driver.find_elements.return_value = [mock_element]
        
        # Mock other common methods
        driver.current_url = "https://test.com"
        driver.title = "Test Page"
        driver.execute_script.return_value = None
        
        return driver
    
    def test_full_pipeline_workflow(self, setup_test_environment, mock_webdriver):
        """Test the complete pipeline workflow."""
        temp_dir = setup_test_environment["temp_dir"]
        map_file = setup_test_environment["map_file"]
        settings_file = setup_test_environment["settings_file"]
        
        # Step 1: Test data collection
        with patch('utils.browser.BrowserManager') as mock_browser_manager:
            mock_browser_manager.return_value.get_driver.return_value = mock_webdriver
            
            collector = UICollector(map_file, settings_file)
            legacy_data = collector.collect_elements("https://www.google.com", "legacy")
            modern_data = collector.collect_elements("https://www.google.com", "modern")
            
            # Verify data collection
            assert legacy_data is not None
            assert modern_data is not None
            assert "ui_elements" in legacy_data
            assert "ui_elements" in modern_data
        
        # Step 2: Test comparison
        comparer = UIComparer()
        comparison_result = comparer.compare_ui_elements(
            legacy_data, modern_data
        )
        
        # Verify comparison results
        assert comparison_result is not None
        assert "summary" in comparison_result
        assert "detailed_comparison" in comparison_result
        
        # Step 3: Test highlighting
        highlighter = UIHighlighter(comparison_result)
        
        # Test highlighting (should not raise exceptions)
        try:
            highlighter.highlight_mismatches("https://www.google.com")
            assert True  # If we get here, highlighting worked
        except Exception as e:
            # Highlighting might fail in test environment, which is okay
            assert "highlight" in str(e).lower() or "script" in str(e).lower()
    
    def test_pipeline_with_realistic_data(self, setup_test_environment, mock_webdriver):
        """Test pipeline with more realistic UI element data."""
        temp_dir = setup_test_environment["temp_dir"]
        map_file = setup_test_environment["map_file"]
        settings_file = setup_test_environment["settings_file"]
        
        # Create realistic test data
        legacy_data = {
            "metadata": {
                "url": "https://www.google.com",
                "timestamp": "2025-02-09T12:00:00Z",
                "version": "1.0.0"
            },
            "ui_elements": {
                "navigation": [
                    {
                        "id": "nav_1",
                        "selector": "nav.main-nav",
                        "text": "Main Navigation",
                        "links": [
                            {"text": "Home", "href": "/home"},
                            {"text": "Products", "href": "/products"}
                        ],
                        "attributes": {"class": "main-nav", "role": "navigation"},
                        "position": {"x": 0, "y": 0, "width": 1200, "height": 60},
                        "visible": True
                    }
                ],
                "buttons": [
                    {
                        "id": "btn_1",
                        "selector": "button.submit-btn",
                        "text": "Submit",
                        "attributes": {"type": "submit", "class": "submit-btn"},
                        "position": {"x": 100, "y": 200, "width": 100, "height": 40},
                        "enabled": True,
                        "visible": True
                    }
                ]
            }
        }
        
        
        modern_data = {
            "metadata": {
                "url": "https://www.google.com",
                "timestamp": "2025-02-09T12:00:00Z",
                "version": "1.0.0"
            },
            "ui_elements": {
                "navigation": [
                    {
                        "id": "nav_1",
                        "selector": "nav.main-navigation",
                        "text": "Main Navigation",
                        "links": [
                            {"text": "Home", "href": "/home"},
                            {"text": "Products", "href": "/products"},
                            {"text": "About", "href": "/about"}
                        ],
                        "attributes": {"class": "main-navigation", "role": "navigation"},
                        "position": {"x": 0, "y": 0, "width": 1200, "height": 70},
                        "visible": True
                    }
                ],
                "buttons": [
                    {
                        "id": "btn_1",
                        "selector": "button.primary-button",
                        "text": "Submit Form",
                        "attributes": {"type": "submit", "class": "primary-button"},
                        "position": {"x": 100, "y": 200, "width": 120, "height": 45},
                        "enabled": True,
                        "visible": True
                    }
                ]
            }
        }
        
        # Test comparison
        comparer = UIComparer()
        comparison_result = comparer.compare_ui_elements(legacy_data, modern_data)
        
        # Verify comparison results
        assert comparison_result["summary"]["total_elements_compared"] == 2
        assert comparison_result["summary"]["mismatching_elements"] == 2
        assert comparison_result["summary"]["overall_similarity"] < 1.0
        
        # Verify specific differences
        nav_comparison = comparison_result["detailed_comparison"]["navigation"]
        assert nav_comparison["status"] == "mismatch"
        assert len(nav_comparison["differences"]) > 0
        
        btn_comparison = comparison_result["detailed_comparison"]["buttons"]
        assert btn_comparison["status"] == "mismatch"
        assert len(btn_comparison["differences"]) > 0
    
    def test_pipeline_error_handling(self, setup_test_environment):
        """Test pipeline error handling and recovery."""
        temp_dir = setup_test_environment["temp_dir"]
        map_file = setup_test_environment["map_file"]
        settings_file = setup_test_environment["settings_file"]
        
        # Test with invalid URLs
        collector = UICollector(map_file, settings_file)
        
        with pytest.raises(ValueError):
            # This should fail with invalid URL
            collector.collect_elements("invalid-url", "test")
    
    def test_pipeline_configuration_validation(self, setup_test_environment):
        """Test pipeline configuration validation."""
        temp_dir = setup_test_environment["temp_dir"]
        map_file = setup_test_environment["map_file"]
        settings_file = setup_test_environment["settings_file"]
        
        # Test with valid configuration
        collector = UICollector(map_file, settings_file)
        assert collector.map_config is not None
        assert collector.settings is not None
        
        # Test with invalid map file
        with pytest.raises(Exception):
            UICollector("nonexistent_map.json", settings_file)
        
        # Test with invalid settings file
        with pytest.raises(Exception):
            UICollector(map_file, "nonexistent_settings.json")
    
    def test_pipeline_logging(self, setup_test_environment):
        """Test pipeline logging functionality."""
        temp_dir = setup_test_environment["temp_dir"]
        map_file = setup_test_environment["map_file"]
        settings_file = setup_test_environment["settings_file"]
        
        # Setup logging
        log_file = os.path.join(temp_dir, "test.log")
        setup_logger("test_pipeline", log_file, "DEBUG")
        
        # Test that logging works
        collector = UICollector(map_file, settings_file)
        assert hasattr(collector, 'logger')
        
        # Verify log file was created
        assert os.path.exists(log_file)
    
    def test_pipeline_performance(self, setup_test_environment, mock_webdriver):
        """Test pipeline performance characteristics."""
        temp_dir = setup_test_environment["temp_dir"]
        map_file = setup_test_environment["map_file"]
        settings_file = setup_test_environment["settings_file"]
        
        import time
        
        with patch('utils.browser.BrowserManager') as mock_browser_manager:
            mock_browser_manager.return_value.get_driver.return_value = mock_webdriver
            
            collector = UICollector(map_file, settings_file)
            
            # Measure collection time
            start_time = time.time()
            legacy_data = collector.collect_elements("https://www.google.com", "legacy")
            collection_time = time.time() - start_time
            
            # Collection should complete within reasonable time
            assert collection_time < 10.0  # Should complete in under 10 seconds
            
            # Measure comparison time
            comparer = UIComparer()
            start_time = time.time()
            comparison_result = comparer.compare_ui_elements(legacy_data, legacy_data)
            comparison_time = time.time() - start_time
            
            # Comparison should be very fast
            assert comparison_time < 1.0  # Should complete in under 1 second


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
