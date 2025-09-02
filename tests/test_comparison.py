"""
Test suite for UI comparison functionality.

This module tests the comparison logic, similarity scoring, and report
generation capabilities of the UI comparison tool.
"""

import pytest
import json
import tempfile
import os
from unittest.mock import Mock, patch
from comparison.comparer import UIComparer
from comparison.highlighter import UIHighlighter


class TestUIComparer:
    """Test the UI comparison functionality."""
    
    @pytest.fixture
    def sample_legacy_data(self):
        """Sample legacy UI data for testing."""
        return {
            "metadata": {
                "url": "https://legacy.example.com",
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
                            {"text": "Products", "href": "/products"},
                            {"text": "About", "href": "/about"}
                        ],
                        "attributes": {
                            "class": "main-nav",
                            "role": "navigation"
                        },
                        "position": {"x": 0, "y": 0, "width": 1200, "height": 60},
                        "visible": True
                    }
                ],
                "buttons": [
                    {
                        "id": "btn_1",
                        "selector": "button.submit-btn",
                        "text": "Submit",
                        "attributes": {
                            "type": "submit",
                            "class": "submit-btn",
                            "disabled": False
                        },
                        "position": {"x": 100, "y": 200, "width": 100, "height": 40},
                        "enabled": True,
                        "visible": True
                    },
                    {
                        "id": "btn_2",
                        "selector": "button.cancel-btn",
                        "text": "Cancel",
                        "attributes": {
                            "type": "button",
                            "class": "cancel-btn",
                            "disabled": False
                        },
                        "position": {"x": 220, "y": 200, "width": 100, "height": 40},
                        "enabled": True,
                        "visible": True
                    }
                ],
                "forms": [
                    {
                        "id": "form_1",
                        "selector": "form.contact-form",
                        "action": "/submit",
                        "method": "POST",
                        "fields": [
                            {"name": "email", "type": "email", "required": True},
                            {"name": "message", "type": "textarea", "required": True}
                        ],
                        "attributes": {
                            "class": "contact-form"
                        },
                        "position": {"x": 50, "y": 150, "width": 400, "height": 300}
                    }
                ]
            }
        }
    
    @pytest.fixture
    def sample_modern_data(self):
        """Sample modern UI data for testing."""
        return {
            "metadata": {
                "url": "https://modern.example.com",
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
                            {"text": "About", "href": "/about"},
                            {"text": "Contact", "href": "/contact"}
                        ],
                        "attributes": {
                            "class": "main-navigation",
                            "role": "navigation",
                            "aria-label": "Main navigation menu"
                        },
                        "position": {"x": 0, "y": 0, "width": 1200, "height": 70},
                        "visible": True
                    }
                ],
                "buttons": [
                    {
                        "id": "btn_1",
                        "selector": "button.primary-button",
                        "text": "Submit Form",
                        "attributes": {
                            "type": "submit",
                            "class": "primary-button",
                            "disabled": False,
                            "aria-label": "Submit the contact form"
                        },
                        "position": {"x": 100, "y": 200, "width": 120, "height": 45},
                        "enabled": True,
                        "visible": True
                    },
                    {
                        "id": "btn_2",
                        "selector": "button.secondary-button",
                        "text": "Cancel",
                        "attributes": {
                            "type": "button",
                            "class": "secondary-button",
                            "disabled": False
                        },
                        "position": {"x": 240, "y": 200, "width": 100, "height": 45},
                        "enabled": True,
                        "visible": True
                    }
                ],
                "forms": [
                    {
                        "id": "form_1",
                        "selector": "form.contact-form-modern",
                        "action": "/api/submit",
                        "method": "POST",
                        "fields": [
                            {"name": "email", "type": "email", "required": True, "placeholder": "Enter your email"},
                            {"name": "message", "type": "textarea", "required": True, "placeholder": "Enter your message"}
                        ],
                        "attributes": {
                            "class": "contact-form-modern",
                            "novalidate": True
                        },
                        "position": {"x": 50, "y": 150, "width": 450, "height": 320}
                    }
                ]
            }
        }
    
    def test_comparer_initialization(self):
        """Test UIComparer initialization."""
        comparer = UIComparer()
        assert comparer is not None
        assert hasattr(comparer, 'settings')
        assert hasattr(comparer, 'logger')
    
    def test_compare_ui_elements_basic(self, sample_legacy_data, sample_modern_data):
        """Test basic UI element comparison."""
        comparer = UIComparer()
        
        # Create temporary files for the data
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as legacy_file:
            json.dump(sample_legacy_data, legacy_file)
            legacy_path = legacy_file.name
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as modern_file:
            json.dump(sample_modern_data, modern_file)
            modern_path = modern_file.name
        
        try:
            result = comparer.compare_ui_elements(legacy_path, modern_path)
        finally:
            # Cleanup
            os.unlink(legacy_path)
            os.unlink(modern_path)
        
        # Verify result structure
        assert "metadata" in result
        assert "summary" in result
        assert "detailed_comparison" in result
        assert "recommendations" in result
        
        # Verify metadata
        assert result["metadata"]["legacy_url"] == "https://legacy.example.com"
        assert result["metadata"]["modern_url"] == "https://modern.example.com"
        
        # Verify summary
        summary = result["summary"]
        # The comparison counts element types, not individual elements
        assert summary["total_elements_compared"] >= 3  # At least 3 element types
        assert summary["mismatching_elements"] > 0
        assert 0 <= summary["overall_similarity"] <= 1
    
    def test_compare_ui_elements_identical(self, sample_legacy_data):
        """Test comparison of identical UI data."""
        comparer = UIComparer()
        
        # Create temporary files for the data
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as legacy_file:
            json.dump(sample_legacy_data, legacy_file)
            legacy_path = legacy_file.name
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as modern_file:
            json.dump(sample_legacy_data, modern_file)  # Same data for identical test
            modern_path = modern_file.name
        
        try:
            result = comparer.compare_ui_elements(legacy_path, modern_path)
        finally:
            # Cleanup
            os.unlink(legacy_path)
            os.unlink(modern_path)
        
        # Should have perfect similarity
        assert result["summary"]["overall_similarity"] == 1.0
        assert result["summary"]["matching_elements"] == result["summary"]["total_elements_compared"]
        assert result["summary"]["mismatching_elements"] == 0
    
    def test_compare_ui_elements_completely_different(self):
        """Test comparison of completely different UI data."""
        legacy_data = {
            "metadata": {"url": "https://legacy.com", "timestamp": "2025-02-09T12:00:00Z", "version": "1.0.0"},
            "ui_elements": {
                "navigation": [{"id": "nav_1", "selector": "nav.old", "text": "Old Nav"}]
            }
        }
        
        modern_data = {
            "metadata": {"url": "https://modern.com", "timestamp": "2025-02-09T12:00:00Z", "version": "1.0.0"},
            "ui_elements": {
                "buttons": [{"id": "btn_1", "selector": "button.new", "text": "New Button"}]
            }
        }
        
        comparer = UIComparer()
        
        # Create temporary files for the data
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as legacy_file:
            json.dump(legacy_data, legacy_file)
            legacy_path = legacy_file.name
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as modern_file:
            json.dump(modern_data, modern_file)
            modern_path = modern_file.name
        
        try:
            result = comparer.compare_ui_elements(legacy_path, modern_path)
        finally:
            # Cleanup
            os.unlink(legacy_path)
            os.unlink(modern_path)
        
        # Should have very low similarity
        assert result["summary"]["overall_similarity"] < 0.5
        assert result["summary"]["mismatching_elements"] > 0
    
    def test_element_type_comparison(self, sample_legacy_data, sample_modern_data):
        """Test comparison of specific element types."""
        comparer = UIComparer()
        
        # Create temporary files for the data
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as legacy_file:
            json.dump(sample_legacy_data, legacy_file)
            legacy_path = legacy_file.name
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as modern_file:
            json.dump(sample_modern_data, modern_file)
            modern_path = modern_file.name
        
        try:
            result = comparer.compare_ui_elements(legacy_path, modern_path)
        finally:
            # Cleanup
            os.unlink(legacy_path)
            os.unlink(modern_path)
        
        # Test navigation comparison
        nav_comparison = result["detailed_comparison"]["navigation"]
        assert nav_comparison["status"] == "mismatch"
        assert len(nav_comparison["differences"]) > 0
        
        # Test button comparison
        btn_comparison = result["detailed_comparison"]["buttons"]
        assert btn_comparison["status"] == "mismatch"
        assert len(btn_comparison["differences"]) > 0
        
        # Test form comparison
        form_comparison = result["detailed_comparison"]["forms"]
        assert form_comparison["status"] == "mismatch"
        assert len(form_comparison["differences"]) > 0
    
    def test_similarity_score_calculation(self):
        """Test similarity score calculation logic."""
        comparer = UIComparer()
        
        # Test identical elements
        score = comparer._calculate_similarity_score(
            {"text": "Hello", "class": "test"},
            {"text": "Hello", "class": "test"}
        )
        assert score == 1.0
        
        # Test partially similar elements
        score = comparer._calculate_similarity_score(
            {"text": "Hello", "class": "test", "selector": "button.test"},
            {"text": "Goodbye", "class": "test", "selector": "button.test"}
        )
        assert 0.5 <= score < 1.0
        
        # Test completely different elements
        score = comparer._calculate_similarity_score(
            {"text": "Hello", "class": "test"},
            {"text": "Goodbye", "class": "different"}
        )
        assert score < 0.5
    
    def test_position_overlap_calculation(self):
        """Test position overlap calculation."""
        comparer = UIComparer()
        
        # Test overlapping elements
        overlap = comparer._calculate_position_overlap(
            {"x": 0, "y": 0, "width": 100, "height": 100},
            {"x": 50, "y": 50, "width": 100, "height": 100}
        )
        assert 0 < overlap < 1.0
        
        # Test non-overlapping elements
        overlap = comparer._calculate_position_overlap(
            {"x": 0, "y": 0, "width": 100, "height": 100},
            {"x": 200, "y": 200, "width": 100, "height": 100}
        )
        assert overlap == 0.0
        
        # Test identical positions
        overlap = comparer._calculate_position_overlap(
            {"x": 0, "y": 0, "width": 100, "height": 100},
            {"x": 0, "y": 0, "width": 100, "height": 100}
        )
        assert overlap == 1.0
    
    def test_attribute_comparison(self):
        """Test attribute comparison logic."""
        comparer = UIComparer()
        
        # Test identical attributes
        differences = comparer._find_attribute_differences(
            {"class": "test", "role": "button"},
            {"class": "test", "role": "button"}
        )
        assert len(differences) == 0
        
        # Test different attributes
        differences = comparer._find_attribute_differences(
            {"class": "test", "role": "button"},
            {"class": "different", "role": "button", "aria-label": "New"}
        )
        assert len(differences) > 0
        
        # Test missing attributes
        differences = comparer._find_attribute_differences(
            {"class": "test", "role": "button"},
            {"class": "test"}
        )
        assert len(differences) > 0
    
    def test_position_difference_detection(self):
        """Test position difference detection."""
        comparer = UIComparer()
        
        # Test identical positions
        differences = comparer._find_position_differences(
            {"x": 100, "y": 200, "width": 150, "height": 50},
            {"x": 100, "y": 200, "width": 150, "height": 50}
        )
        assert len(differences) == 0
        
        # Test different positions
        differences = comparer._find_position_differences(
            {"x": 100, "y": 200, "width": 150, "height": 50},
            {"x": 150, "y": 250, "width": 150, "height": 50}
        )
        assert len(differences) > 0
        
        # Test different sizes
        differences = comparer._find_position_differences(
            {"x": 100, "y": 200, "width": 150, "height": 50},
            {"x": 100, "y": 200, "width": 200, "height": 60}
        )
        assert len(differences) > 0
    
    def test_recommendations_generation(self, sample_legacy_data, sample_modern_data):
        """Test automatic recommendations generation."""
        comparer = UIComparer()
        
        # Create temporary files for the data
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as legacy_file:
            json.dump(sample_legacy_data, legacy_file)
            legacy_path = legacy_file.name
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as modern_file:
            json.dump(sample_modern_data, modern_file)
            modern_path = modern_file.name
        
        try:
            result = comparer.compare_ui_elements(legacy_path, modern_path)
        finally:
            # Cleanup
            os.unlink(legacy_path)
            os.unlink(modern_path)
        
        recommendations = result["recommendations"]
        assert len(recommendations) > 0
        assert all(isinstance(rec, str) for rec in recommendations)
        
        # Should have recommendations for accessibility improvements
        accessibility_recs = [rec for rec in recommendations if "aria" in rec.lower()]
        assert len(accessibility_recs) > 0
    
    def test_comparison_report_saving(self, sample_legacy_data, sample_modern_data):
        """Test saving comparison report to file."""
        comparer = UIComparer()
        
        # Create temporary files for the data
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as legacy_file:
            json.dump(sample_legacy_data, legacy_file)
            legacy_path = legacy_file.name
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as modern_file:
            json.dump(sample_modern_data, modern_file)
            modern_path = modern_file.name
        
        try:
            result = comparer.compare_ui_elements(legacy_path, modern_path)
        finally:
            # Cleanup
            os.unlink(legacy_path)
            os.unlink(modern_path)
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            temp_file = f.name
        
        try:
            # Save report
            comparer.save_comparison_report(result, temp_file)
            
            # Verify file was created and contains valid JSON
            assert os.path.exists(temp_file)
            
            with open(temp_file, 'r') as f:
                saved_data = json.load(f)
            
            # Verify saved data matches original
            assert saved_data["metadata"]["legacy_url"] == result["metadata"]["legacy_url"]
            assert saved_data["metadata"]["modern_url"] == result["metadata"]["modern_url"]
            assert saved_data["summary"]["total_elements_compared"] == result["summary"]["total_elements_compared"]
        
        finally:
            # Cleanup
            if os.path.exists(temp_file):
                os.unlink(temp_file)
    
    def test_comparison_with_missing_elements(self):
        """Test comparison when some element types are missing from one dataset."""
        legacy_data = {
            "metadata": {"url": "https://legacy.com", "timestamp": "2025-02-09T12:00:00Z", "version": "1.0.0"},
            "ui_elements": {
                "navigation": [{"id": "nav_1", "selector": "nav", "text": "Navigation"}],
                "buttons": [{"id": "btn_1", "selector": "button", "text": "Button"}]
            }
        }
        
        modern_data = {
            "metadata": {"url": "https://modern.com", "timestamp": "2025-02-09T12:00:00Z", "version": "1.0.0"},
            "ui_elements": {
                "navigation": [{"id": "nav_1", "selector": "nav", "text": "Navigation"}]
                # Missing buttons
            }
        }
        
        comparer = UIComparer()
        
        # Create temporary files for the data
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as legacy_file:
            json.dump(legacy_data, legacy_file)
            legacy_path = legacy_file.name
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as modern_file:
            json.dump(modern_data, modern_file)
            modern_path = modern_file.name
        
        try:
            result = comparer.compare_ui_elements(legacy_path, modern_path)
        finally:
            # Cleanup
            os.unlink(legacy_path)
            os.unlink(modern_path)
        
        # Should handle missing elements gracefully
        assert result["summary"]["missing_elements"] > 0
        assert "buttons" in result["detailed_comparison"]
        assert result["detailed_comparison"]["buttons"]["status"] == "missing"
    
    def test_comparison_performance(self, sample_legacy_data, sample_modern_data):
        """Test comparison performance with larger datasets."""
        import time
        
        # Create larger datasets
        large_legacy = sample_legacy_data.copy()
        large_modern = sample_modern_data.copy()
        
        # Add more elements
        for i in range(100):
            large_legacy["ui_elements"]["buttons"].append({
                "id": f"btn_{i+3}",
                "selector": f"button.btn-{i}",
                "text": f"Button {i}",
                "attributes": {"class": f"btn-{i}"},
                "position": {"x": i*10, "y": i*10, "width": 100, "height": 40},
                "enabled": True,
                "visible": True
            })
            
            large_modern["ui_elements"]["buttons"].append({
                "id": f"btn_{i+3}",
                "selector": f"button.btn-{i}",
                "text": f"Button {i}",
                "attributes": {"class": f"btn-{i}"},
                "position": {"x": i*10, "y": i*10, "width": 100, "height": 40},
                "enabled": True,
                "visible": True
            })
        
        comparer = UIComparer()
        
        # Create temporary files for the data
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as legacy_file:
            json.dump(large_legacy, legacy_file)
            legacy_path = legacy_file.name
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as modern_file:
            json.dump(large_modern, modern_file)
            modern_path = modern_file.name
        
        try:
            # Measure comparison time
            start_time = time.time()
            result = comparer.compare_ui_elements(legacy_path, modern_path)
            comparison_time = time.time() - start_time
        finally:
            # Cleanup
            os.unlink(legacy_path)
            os.unlink(modern_path)
        
        # Should complete within reasonable time
        assert comparison_time < 5.0  # Should complete in under 5 seconds
        assert result["summary"]["total_elements_compared"] > 100


class TestUIHighlighter:
    """Test the UI highlighting functionality."""
    
    @pytest.fixture
    def sample_comparison_result(self):
        """Sample comparison result for testing highlighting."""
        return {
            "metadata": {
                "legacy_url": "https://legacy.example.com",
                "modern_url": "https://modern.example.com"
            },
            "detailed_comparison": {
                "navigation": {
                    "status": "mismatch",
                    "differences": [
                        {
                            "type": "text_change",
                            "legacy": "Main Navigation",
                            "modern": "Main Navigation",
                            "severity": "low"
                        }
                    ]
                },
                "buttons": {
                    "status": "mismatch",
                    "differences": [
                        {
                            "type": "size_change",
                            "legacy": {"width": 100, "height": 40},
                            "modern": {"width": 120, "height": 45},
                            "severity": "medium"
                        }
                    ]
                }
            }
        }
    
    def test_highlighter_initialization(self, sample_comparison_result):
        """Test UIHighlighter initialization."""
        # Create temporary settings file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as settings_file:
            json.dump({"highlight_colors": {"mismatch": "#ff0000"}}, settings_file)
            settings_path = settings_file.name
        
        try:
            highlighter = UIHighlighter(settings_path)
            assert highlighter is not None
            assert hasattr(highlighter, 'logger')
        finally:
            os.unlink(settings_path)
    
    def test_highlight_color_selection(self, sample_comparison_result):
        """Test highlight color selection based on severity."""
        # Create temporary settings file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as settings_file:
            json.dump({"highlight_colors": {"mismatch": "#ff0000"}}, settings_file)
            settings_path = settings_file.name
        
        try:
            highlighter = UIHighlighter(settings_path)
        finally:
            os.unlink(settings_path)
        
        # Test different severity levels
        low_color = highlighter._get_highlight_color("low")
        medium_color = highlighter._get_highlight_color("medium")
        high_color = highlighter._get_highlight_color("high")
        
        assert low_color is not None
        assert medium_color is not None
        assert high_color is not None
        assert low_color != medium_color or medium_color != high_color
    
    def test_highlight_script_generation(self, sample_comparison_result):
        """Test JavaScript highlight script generation."""
        # Create temporary settings file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as settings_file:
            json.dump({"highlight_colors": {"mismatch": "#ff0000"}}, settings_file)
            settings_path = settings_file.name
        
        try:
            highlighter = UIHighlighter(settings_path)
        finally:
            os.unlink(settings_path)
        
        # Test that highlight script is generated
        script = highlighter._add_element_highlight(
            "test-selector",
            "mismatch",
            "#ff0000",
            "Test difference description"
        )
        
        assert script is not None
        assert "test-selector" in script
        assert "#ff0000" in script
        assert "Test difference description" in script
    
    def test_highlight_legend_generation(self, sample_comparison_result):
        """Test highlight legend generation."""
        # Create temporary settings file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as settings_file:
            json.dump({"highlight_colors": {"mismatch": "#ff0000"}}, settings_file)
            settings_path = settings_file.name
        
        try:
            highlighter = UIHighlighter(settings_path)
        finally:
            os.unlink(settings_path)
        
        legend_script = highlighter._add_highlight_legend()
        assert legend_script is not None
        assert "legend" in legend_script.lower()
        assert "mismatch" in legend_script.lower()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
