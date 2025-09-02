# UI Comparison Pipeline

A comprehensive Python-based UI comparison tool that automatically detects differences between web interfaces, collects UI elements, and provides visual highlighting for quality assurance and regression testing.

## 🚀 Features

- **Automated UI Collection**: Collects UI elements from web pages using Selenium WebDriver
- **Smart Element Matching**: Intelligent matching using ID-based and text similarity algorithms
- **Visual Highlighting**: Real-time highlighting of differences with color-coded indicators
- **Responsive Testing**: Support for multiple viewport sizes and responsive design testing
- **Comprehensive Reporting**: Detailed comparison reports with similarity scores and recommendations
- **Real-time Testing**: Live testing against actual websites (e.g., Google.com)

## 🏗️ Architecture

```
UI_Compare/
├── collectors/          # UI element collection modules
├── comparison/          # Comparison and analysis engines
├── utils/              # Browser management and logging utilities
├── config/             # Configuration files and element mappings
├── tests/              # Comprehensive test suites
└── requirements.txt    # Python dependencies
```

## 📋 Requirements

- Python 3.8+
- Chrome/Chromium browser
- ChromeDriver

## 🛠️ Installation

1. **Clone the repository:**
   ```bash
   git clone <your-github-repo-url>
   cd UI_Compare
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install ChromeDriver:**
   - Download from [ChromeDriver Downloads](https://chromedriver.chromium.org/)
   - Add to your system PATH

## 🎯 Quick Start

### Basic Usage

```python
from collectors.collector import UICollector
from comparison.comparer import UIComparer
from comparison.highlighter import UIHighlighter

# Initialize collector
collector = UICollector("config/map.json", "config/settings.json")

# Collect UI elements
legacy_data = collector.collect_elements("https://legacy-site.com", "legacy")
modern_data = collector.collect_elements("https://modern-site.com", "modern")

# Compare interfaces
comparer = UIComparer()
comparison_result = comparer.compare_ui_elements(legacy_data, modern_data)

# Highlight differences
highlighter = UIHighlighter(comparison_result)
highlighter.highlight_mismatches("https://modern-site.com")
```

### Running Tests

```bash
# Run all tests
python -m pytest tests/ -v

# Run Google comparison tests (with visible browser)
python -m pytest tests/test_google_comparison.py::TestGoogleComparison::test_google_visual_highlighting -v -s

# Run specific test suite
python -m pytest tests/test_full_pipeline.py -v
```

## 🧪 Test Suites

### 1. Full Pipeline Tests
- End-to-end workflow testing
- Configuration validation
- Error handling and recovery
- Performance benchmarking
- Logging verification

### 2. Google.com Integration Tests
- Real-world website testing
- Live UI element collection
- Visual highlighting demonstration
- Responsive design testing
- Search functionality validation

### 3. Component Tests
- Individual module testing
- Edge case handling
- Mock data validation

## 🔧 Configuration

### Map Configuration (`config/map.json`)
Defines UI elements to collect and their properties:

```json
{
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
  }
}
```

### Settings Configuration (`config/settings.json`)
Browser and collection settings:

```json
{
  "urls": {
    "legacy": "https://legacy-site.com",
    "modern": "https://modern-site.com"
  },
  "browser": {
    "headless": false,
    "window_size": "1920x1080"
  },
  "timeouts": {
    "page_load": 15,
    "element_wait": 10
  }
}
```

## 🎨 Visual Highlighting

The system provides real-time visual feedback:

- **Red Borders**: High-priority issues
- **Yellow Highlights**: Medium-priority warnings
- **Blue Indicators**: Low-priority information
- **Interactive Legends**: Detailed issue explanations
- **Overlay Boxes**: Area-based highlighting

## 📊 Output Examples

### Comparison Report
```json
{
  "summary": {
    "total_elements_compared": 15,
    "mismatching_elements": 3,
    "overall_similarity": 0.8
  },
  "detailed_comparison": {
    "navigation": {
      "status": "mismatch",
      "differences": [
        {
          "type": "attribute_change",
          "element_id": "nav_1",
          "differences": {
            "class": {
              "legacy": "main-nav",
              "modern": "main-navigation"
            }
          }
        }
      ]
    }
  }
}
```

## 🚀 Advanced Features

### Responsive Design Testing
```python
# Test across multiple viewport sizes
viewports = [
    (1920, 1080, "desktop"),
    (768, 1024, "tablet"),
    (375, 667, "mobile")
]

for width, height, device in viewports:
    browser_driver.set_window_size(width, height)
    collected_data = collector.collect_elements(url, device)
```

### Custom Element Selectors
```python
# Define custom selectors for specific elements
"custom_element": {
    "selectors": ["[data-testid='unique-element']", ".fallback-class"],
    "attributes": ["data-testid", "aria-label"],
    "properties": ["text", "visible", "enabled"]
}
```

## 🔍 Use Cases

- **QA Testing**: Automated regression testing for UI changes
- **Design Validation**: Ensure design consistency across versions
- **Accessibility Testing**: Verify UI element properties and attributes
- **Performance Monitoring**: Track UI element collection and comparison times
- **Cross-browser Testing**: Validate UI consistency across different browsers

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

- **Issues**: Report bugs and feature requests via GitHub Issues
- **Documentation**: Check the inline code documentation and test examples
- **Examples**: Run the Google comparison tests to see the system in action

## 🎉 Acknowledgments

- Built with Selenium WebDriver for web automation
- Uses pytest for comprehensive testing
- Chrome/Chromium for browser automation
- Python community for excellent libraries and tools

---

**Ready to revolutionize your UI testing?** 🚀

Run the Google comparison test to see the magic in action:
```bash
python -m pytest tests/test_google_comparison.py::TestGoogleComparison::test_google_visual_highlighting -v -s
```
