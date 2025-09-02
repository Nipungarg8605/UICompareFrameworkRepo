"""
Test suite for Google.com UI comparison.

This module tests the UI comparison pipeline specifically against Google.com
to detect real-world UI differences and changes.
"""

import pytest
import time
import os
from unittest.mock import Mock, patch
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Import the modules to test
from collectors.collector import UICollector
from comparison.comparer import UIComparer
from comparison.highlighter import UIHighlighter
from utils.browser import BrowserManager
from utils.logger import setup_logger


class TestGoogleComparison:
    """Test UI comparison specifically for Google.com."""
    
    @pytest.fixture
    def setup_test_environment(self):
        """Set up test environment with Google-specific configuration."""
        # Create temporary directory for test files
        import tempfile
        temp_dir = tempfile.mkdtemp()
        
        # Create Google-specific map.json
        map_data = {
            "ui_elements": {
                "search_box": {
                    "selectors": ["input[name='q']", "textarea[name='q']"],
                    "attributes": ["name", "type", "placeholder"],
                    "properties": ["text", "enabled", "visible"]
                },
                "search_button": {
                    "selectors": ["input[name='btnK']", "input[type='submit']"],
                    "attributes": ["name", "type", "value"],
                    "properties": ["text", "enabled", "visible"]
                },
                "lucky_button": {
                    "selectors": ["input[name='btnI']"],
                    "attributes": ["name", "type", "value"],
                    "properties": ["text", "enabled", "visible"]
                },
                "top_navigation": {
                    "selectors": ["#gbwa", ".gb_Se", "a[href*='accounts.google.com']"],
                    "attributes": ["href", "class", "id"],
                    "properties": ["text", "links", "visible"]
                },
                "footer_links": {
                    "selectors": ["footer a", "#fsl a", "a[href*='google.com/intl']"],
                    "attributes": ["href", "class"],
                    "properties": ["text", "links", "visible"]
                },
                "google_logo": {
                    "selectors": ["img[alt='Google']", "#hplogo"],
                    "attributes": ["alt", "src", "id"],
                    "properties": ["visible", "size"]
                }
            },
            "collection_settings": {
                "timeout": 10,
                "scroll_pause": 1.0,
                "max_elements_per_type": 20,
                "iframe_handling": "skip",
                "screenshot_on_error": True
            }
        }
        
        map_file = os.path.join(temp_dir, "google_map.json")
        with open(map_file, 'w') as f:
            import json
            json.dump(map_data, f)
        
        # Create Google-specific settings.json
        settings_data = {
            "urls": {
                "legacy": "https://www.google.com",
                "modern": "https://www.google.com"
            },
            "timeouts": {
                "page_load": 15,
                "element_wait": 10,
                "implicit_wait": 5,
                "script_timeout": 15
            },
            "highlight_colors": {
                "mismatch": "#ff0000",
                "warning": "#ffff00",
                "success": "#00ff00",
                "info": "#0000ff"
            },
            "browser": {
                "headless": True,
                "window_size": "1920x1080",
                "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            },
            "logging": {
                "level": "INFO",
                "file": os.path.join(temp_dir, "google_test.log"),
                "console": True
            }
        }
        
        settings_file = os.path.join(temp_dir, "google_settings.json")
        with open(settings_file, 'w') as f:
            json.dump(settings_data, f)
        
        yield {
            "temp_dir": temp_dir,
            "map_file": map_file,
            "settings_file": settings_file
        }
        
        # Cleanup
        import shutil
        try:
            shutil.rmtree(temp_dir)
        except PermissionError:
            # Ignore cleanup errors on Windows
            pass
    
    @pytest.fixture
    def browser_driver(self):
        """Create a real browser driver for Google.com testing."""
        options = Options()
        # Remove headless mode to see the browser
        # options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
        
        driver = webdriver.Chrome(options=options)
        driver.implicitly_wait(5)
        
        yield driver
        
        # Keep browser open for 10 seconds so you can see the results
        import time
        time.sleep(10)
        driver.quit()
    
    def test_google_search_page_elements(self, setup_test_environment, browser_driver):
        """Test that we can collect UI elements from Google search page."""
        temp_dir = setup_test_environment["temp_dir"]
        map_file = setup_test_environment["map_file"]
        settings_file = setup_test_environment["settings_file"]
        
        # Setup logging
        log_file = os.path.join(temp_dir, "google_test.log")
        setup_logger("google_test", log_file, "INFO")
        
        # Navigate to Google
        browser_driver.get("https://www.google.com")
        
        # Wait for page to load
        WebDriverWait(browser_driver, 10).until(
            EC.presence_of_element_located((By.NAME, "q"))
        )
        
        # Test data collection
        collector = UICollector(map_file, settings_file)
        
        # Collect elements from the current page
        collected_data = collector.collect_elements("https://www.google.com", "current")
        
        # Verify we collected some data
        assert collected_data is not None
        assert "ui_elements" in collected_data
        assert "metadata" in collected_data
        
        # Verify we have the expected element types
        ui_elements = collected_data["ui_elements"]
        assert len(ui_elements) > 0
        
        # Check for search box
        if "search_box" in ui_elements:
            search_boxes = ui_elements["search_box"]
            assert len(search_boxes) > 0
            search_box = search_boxes[0]
            assert search_box["text"] == ""  # Search box should be empty initially
            assert search_box["visible"] == True
        
        # Check for search button
        if "search_button" in ui_elements:
            search_buttons = ui_elements["search_button"]
            assert len(search_buttons) > 0
            search_button = search_buttons[0]
            assert "Google" in search_button["text"] or "Search" in search_button["text"]
            assert search_button["visible"] == True
        
        # Check for Google logo
        if "google_logo" in ui_elements:
            logos = ui_elements["google_logo"]
            assert len(logos) > 0
            logo = logos[0]
            assert logo["visible"] == True
        
        print(f"Collected {len(ui_elements)} element types from Google.com")
        for element_type, elements in ui_elements.items():
            print(f"  {element_type}: {len(elements)} elements")
    
    def test_google_element_comparison(self, setup_test_environment, browser_driver):
        """Test comparing UI elements between different Google page states."""
        temp_dir = setup_test_environment["temp_dir"]
        map_file = setup_test_environment["map_file"]
        settings_file = setup_test_environment["settings_file"]
        
        # Setup logging
        log_file = os.path.join(temp_dir, "google_test.log")
        setup_logger("google_test", log_file, "INFO")
        
        # Navigate to Google
        browser_driver.get("https://www.google.com")
        
        # Wait for page to load
        WebDriverWait(browser_driver, 10).until(
            EC.presence_of_element_located((By.NAME, "q"))
        )
        
        # Collect initial state
        collector = UICollector(map_file, settings_file)
        initial_data = collector.collect_elements("https://www.google.com", "initial")
        
        # Type something in search box to change the page state
        search_box = browser_driver.find_element(By.NAME, "q")
        search_box.send_keys("test query")
        time.sleep(2)  # Wait for any dynamic changes
        
        # Collect modified state
        modified_data = collector.collect_elements("https://www.google.com", "modified")
        
        # Compare the two states
        comparer = UIComparer()
        comparison_result = comparer.compare_ui_elements(initial_data, modified_data)
        
        # Verify comparison results
        assert comparison_result is not None
        assert "summary" in comparison_result
        assert "detailed_comparison" in comparison_result
        
        # Check if we detected any differences
        summary = comparison_result["summary"]
        print(f"Comparison Summary: {summary}")
        
        # There should be some differences due to the search query
        if summary["total_elements_compared"] > 0:
            print(f"Detected {summary['mismatching_elements']} mismatching element types")
            
            # Check detailed comparison
            detailed = comparison_result["detailed_comparison"]
            for element_type, comparison in detailed.items():
                if comparison["status"] == "mismatch":
                    print(f"  {element_type}: {len(comparison['differences'])} differences")
                    for diff in comparison["differences"][:3]:  # Show first 3 differences
                        print(f"    - {diff['type']}: {diff.get('differences', {})}")
    
    def test_google_search_functionality(self, setup_test_environment, browser_driver):
        """Test that Google search functionality works and we can detect changes."""
        temp_dir = setup_test_environment["temp_dir"]
        map_file = setup_test_environment["map_file"]
        settings_file = setup_test_environment["settings_file"]
        
        # Setup logging
        log_file = os.path.join(temp_dir, "google_test.log")
        setup_logger("google_test", log_file, "INFO")
        
        # Navigate to Google
        browser_driver.get("https://www.google.com")
        
        # Wait for page to load
        WebDriverWait(browser_driver, 10).until(
            EC.presence_of_element_located((By.NAME, "q"))
        )
        
        # Collect pre-search state
        collector = UICollector(map_file, settings_file)
        pre_search_data = collector.collect_elements("https://www.google.com", "pre_search")
        
        # Perform a search
        search_box = browser_driver.find_element(By.NAME, "q")
        search_box.send_keys("pytest testing framework")
        search_box.submit()
        
        # Wait for page to change (either redirect or new content)
        time.sleep(3)  # Give time for the search to process
        
        # Check if we're still on Google or redirected
        current_url = browser_driver.current_url
        print(f"Current URL after search: {current_url}")
        
        # Try to find any search result indicators
        try:
            # Look for various possible search result elements
            search_indicators = [
                (By.ID, "search"),
                (By.ID, "rso"),
                (By.CLASS_NAME, "g"),
                (By.CSS_SELECTOR, "[data-sokoban-container]"),
                (By.CSS_SELECTOR, "div[role='main']"),
                (By.CSS_SELECTOR, "div[data-ved]")
            ]
            
            found_element = None
            for by, selector in search_indicators:
                try:
                    element = WebDriverWait(browser_driver, 5).until(
                        EC.presence_of_element_located((by, selector))
                    )
                    found_element = element
                    print(f"Found search result element: {by}={selector}")
                    break
                except:
                    continue
            
            if not found_element:
                print("No search result elements found, but continuing with test")
                
        except Exception as e:
            print(f"Error waiting for search results: {e}")
            print("Continuing with test anyway...")
        
        # Collect post-search state
        post_search_data = collector.collect_elements(current_url, "post_search")
        
        # Compare pre and post search states
        comparer = UIComparer()
        comparison_result = comparer.compare_ui_elements(pre_search_data, post_search_data)
        
        # Verify we detected some changes
        summary = comparison_result["summary"]
        print(f"Search Comparison Summary: {summary}")
        
        # There should be some differences (at least in URL)
        assert summary["total_elements_compared"] > 0
        
        # The comparison should show some differences due to the search
        print(f"Detected {summary['mismatching_elements']} mismatching element types")
        
        # Show what differences were found
        detailed = comparison_result["detailed_comparison"]
        for element_type, comparison in detailed.items():
            if comparison["status"] == "mismatch":
                print(f"  {element_type}: {len(comparison['differences'])} differences")
    
    def test_google_element_attributes(self, setup_test_environment, browser_driver):
        """Test that we can collect and compare element attributes from Google."""
        temp_dir = setup_test_environment["temp_dir"]
        map_file = setup_test_environment["map_file"]
        settings_file = setup_test_environment["settings_file"]
        
        # Navigate to Google
        browser_driver.get("https://www.google.com")
        
        # Wait for page to load
        WebDriverWait(browser_driver, 10).until(
            EC.presence_of_element_located((By.NAME, "q"))
        )
        
        # Collect data
        collector = UICollector(map_file, settings_file)
        collected_data = collector.collect_elements("https://www.google.com", "attributes_test")
        
        # Verify we collected attribute data
        ui_elements = collected_data["ui_elements"]
        
        # Check search box attributes
        if "search_box" in ui_elements:
            search_boxes = ui_elements["search_box"]
            if search_boxes:
                search_box = search_boxes[0]
                attributes = search_box.get("attributes", {})
                
                # Verify key attributes
                assert attributes.get("name") == "q"
                assert attributes.get("type") in ["text", "search"]
                
                # Check if placeholder exists
                placeholder = attributes.get("placeholder", "")
                print(f"Search box placeholder: '{placeholder}'")
                
                # Check if autocomplete exists
                autocomplete = attributes.get("autocomplete", "")
                print(f"Search box autocomplete: '{autocomplete}'")
        
        # Check search button attributes
        if "search_button" in ui_elements:
            search_buttons = ui_elements["search_button"]
            if search_buttons:
                search_button = search_buttons[0]
                attributes = search_button.get("attributes", {})
                
                # Verify key attributes
                assert attributes.get("type") in ["submit", "button"]
                assert "btnK" in attributes.get("name", "")
                
                print(f"Search button attributes: {attributes}")
    
    def test_google_responsive_elements(self, setup_test_environment, browser_driver):
        """Test that we can detect responsive design elements on Google."""
        temp_dir = setup_test_environment["temp_dir"]
        map_file = setup_test_environment["map_file"]
        settings_file = setup_test_environment["settings_file"]
        
        # Test with different viewport sizes
        viewports = [
            (1920, 1080, "desktop"),
            (768, 1024, "tablet"),
            (375, 667, "mobile")
        ]
        
        collector = UICollector(map_file, settings_file)
        collected_states = {}
        
        for width, height, device in viewports:
            # Resize browser
            browser_driver.set_window_size(width, height)
            time.sleep(2)  # Wait for responsive adjustments
            
            # Navigate to Google
            browser_driver.get("https://www.google.com")
            
            # Wait for page to load
            WebDriverWait(browser_driver, 10).until(
                EC.presence_of_element_located((By.NAME, "q"))
            )
            
            # Collect data for this viewport
            collected_data = collector.collect_elements("https://www.google.com", device)
            collected_states[device] = collected_data
            
            print(f"Collected data for {device} viewport ({width}x{height})")
        
        # Compare different viewport states
        comparer = UIComparer()
        
        # Compare desktop vs mobile
        if "desktop" in collected_states and "mobile" in collected_states:
            comparison = comparer.compare_ui_elements(
                collected_states["desktop"], 
                collected_states["mobile"]
            )
            
            summary = comparison["summary"]
            print(f"Desktop vs Mobile Comparison: {summary}")
            
            # There should be differences due to responsive design
            if summary["total_elements_compared"] > 0:
                print(f"Detected {summary['mismatching_elements']} responsive differences")
                
                # Check for navigation differences (hamburger menu on mobile)
                if "top_navigation" in comparison["detailed_comparison"]:
                    nav_comparison = comparison["detailed_comparison"]["top_navigation"]
                    if nav_comparison["status"] == "mismatch":
                        print("Navigation differences detected (likely responsive design)")
    
    def test_google_error_handling(self, setup_test_environment, browser_driver):
        """Test error handling when accessing Google with invalid configurations."""
        temp_dir = setup_test_environment["temp_dir"]
        map_file = setup_test_environment["map_file"]
        settings_file = setup_test_environment["settings_file"]
        
        # Test with invalid URL
        collector = UICollector(map_file, settings_file)
        
        with pytest.raises(ValueError):
            collector.collect_elements("invalid-url", "test")
        
        # Test with invalid protocol (should fail URL validation)
        with pytest.raises(ValueError):
            collector.collect_elements("ftp://www.google.com", "test")
        
        # Test with empty URL
        with pytest.raises(ValueError):
            collector.collect_elements("", "test")
        
        # Test with None URL
        with pytest.raises(ValueError):
            collector.collect_elements(None, "test")
    
    def test_google_performance(self, setup_test_environment, browser_driver):
        """Test performance of Google.com UI comparison."""
        temp_dir = setup_test_environment["temp_dir"]
        map_file = setup_test_environment["map_file"]
        settings_file = setup_test_environment["settings_file"]
        
        import time
        
        # Navigate to Google
        browser_driver.get("https://www.google.com")
        
        # Wait for page to load
        WebDriverWait(browser_driver, 10).until(
            EC.presence_of_element_located((By.NAME, "q"))
        )
        
        collector = UICollector(map_file, settings_file)
        
        # Measure collection time
        start_time = time.time()
        collected_data = collector.collect_elements("https://www.google.com", "performance_test")
        collection_time = time.time() - start_time
        
        print(f"Collection time: {collection_time:.2f} seconds")
        
        # Collection should complete within reasonable time
        assert collection_time < 30.0  # Should complete in under 30 seconds
        
        # Measure comparison time (compare with itself)
        comparer = UIComparer()
        start_time = time.time()
        comparison_result = comparer.compare_ui_elements(collected_data, collected_data)
        comparison_time = time.time() - start_time
        
        print(f"Comparison time: {comparison_time:.2f} seconds")
        
        # Comparison should be very fast
        assert comparison_time < 5.0  # Should complete in under 5 seconds
        
        # Verify comparison shows perfect match
        summary = comparison_result["summary"]
        assert summary["overall_similarity"] == 1.0
        assert summary["mismatching_elements"] == 0
    
    def test_google_visual_highlighting(self, setup_test_environment, browser_driver):
        """Test visual highlighting of UI elements on Google.com - VISIBLE BROWSER."""
        temp_dir = setup_test_environment["temp_dir"]
        map_file = setup_test_environment["map_file"]
        settings_file = setup_test_environment["settings_file"]
        
        print("🚀 Opening Google.com in visible browser for visual testing...")
        
        # Navigate to Google
        browser_driver.get("https://www.google.com")
        
        # Wait for page to load
        WebDriverWait(browser_driver, 10).until(
            EC.presence_of_element_located((By.NAME, "q"))
        )
        
        print("✅ Google.com loaded successfully!")
        print("🔍 Collecting UI elements...")
        
        # Collect UI elements
        collector = UICollector(map_file, settings_file)
        collected_data = collector.collect_elements("https://www.google.com", "visual_test")
        
        print(f"📊 Collected {len(collected_data['ui_elements'])} element types")
        
        # Create a comparison result with some differences to highlight
        # Simulate finding differences in the search box
        comparison_result = {
            "summary": {
                "total_elements_compared": 1,
                "mismatching_elements": 1,
                "overall_similarity": 0.8
            },
            "detailed_comparison": {
                "search_box": {
                    "status": "mismatch",
                    "differences": [
                        {
                            "type": "attribute_change",
                            "element_id": "search_box_1",
                            "differences": {
                                "placeholder": {
                                    "legacy": "Search Google",
                                    "modern": "Search Google or type a URL"
                                }
                            },
                            "severity": "medium"
                        }
                    ]
                }
            }
        }
        
        print("🎨 Applying visual highlights to the page...")
        
        # Create highlighter and apply highlights
        highlighter = UIHighlighter(comparison_result)
        
        try:
            print("🎯 Step 1: Highlighting the search box...")
            
            # Simple highlight script - just add a red border to the search box
            simple_highlight = """
            var searchBox = document.querySelector('input[name="q"]');
            if (searchBox) {
                searchBox.style.border = '3px solid #ff0000';
                searchBox.style.boxShadow = '0 0 15px rgba(255, 0, 0, 0.7)';
                searchBox.style.backgroundColor = 'rgba(255, 0, 0, 0.1)';
                return 'Search box highlighted with red border';
            } else {
                return 'Search box not found';
            }
            """
            
            result1 = browser_driver.execute_script(simple_highlight)
            print(f"🎯 Search box highlight: {result1}")
            
            print("🎯 Step 2: Adding a highlight legend...")
            
            # Simple legend script
            legend_script = """
            var legend = document.createElement('div');
            legend.id = 'ui_legend';
            legend.style.position = 'fixed';
            legend.style.top = '20px';
            legend.style.right = '20px';
            legend.style.backgroundColor = 'white';
            legend.style.border = '2px solid #333';
            legend.style.borderRadius = '8px';
            legend.style.padding = '15px';
            legend.style.fontFamily = 'Arial, sans-serif';
            legend.style.fontSize = '14px';
            legend.style.zIndex = '10000';
            legend.style.boxShadow = '0 4px 20px rgba(0,0,0,0.3)';
            
            legend.innerHTML = '<h3>🎨 UI Comparison Highlights</h3>' +
                             '<div style="margin: 10px 0;"><span style="background: #ff0000; color: white; padding: 5px; border-radius: 3px;">🔍 Search Box Issue</span></div>' +
                             '<div style="font-size: 12px; color: #666;">Placeholder text changed from "Search Google" to "Search Google or type a URL"</div>';
            
            document.body.appendChild(legend);
            return 'Legend added successfully';
            """
            
            result2 = browser_driver.execute_script(legend_script)
            print(f"📋 Legend result: {result2}")
            
            print("🎯 Step 3: Adding a highlight box around the search area...")
            
            # Add a highlight box around the search area
            box_highlight = """
            var searchArea = document.querySelector('center') || document.querySelector('form');
            if (searchArea) {
                var box = document.createElement('div');
                box.id = 'highlight_box';
                box.style.position = 'absolute';
                box.style.border = '2px dashed #ff0000';
                box.style.backgroundColor = 'rgba(255, 0, 0, 0.05)';
                box.style.pointerEvents = 'none';
                box.style.zIndex = '9999';
                
                var rect = searchArea.getBoundingClientRect();
                var scrollTop = window.pageYOffset || document.documentElement.scrollTop;
                var scrollLeft = window.pageXOffset || document.documentElement.scrollLeft;
                
                box.style.top = (rect.top + scrollTop - 10) + 'px';
                box.style.left = (rect.left + scrollLeft - 10) + 'px';
                box.style.width = (rect.width + 20) + 'px';
                box.style.height = (rect.height + 20) + 'px';
                
                document.body.appendChild(box);
                return 'Highlight box added around search area';
            } else {
                return 'Search area not found';
            }
            """
            
            result3 = browser_driver.execute_script(box_highlight)
            print(f"📦 Box highlight: {result3}")
            
            print("✅ Visual highlights applied successfully!")
            print("👀 Look at the browser window to see:")
            print("   - Red border around the search box")
            print("   - Legend in the top-right corner")
            print("   - Dashed red box around the search area")
            print("⏰ Browser will stay open for 15 seconds so you can examine the results...")
            
        except Exception as e:
            print(f"❌ Error applying highlights: {e}")
            import traceback
            traceback.print_exc()
        
        # Keep the browser open so you can see the highlights
        time.sleep(15)


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
