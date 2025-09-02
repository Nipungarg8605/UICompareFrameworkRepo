import json
from pathlib import Path
from difflib import SequenceMatcher

class UIComparer:
    def __init__(self, legacy_path=None, modern_path=None, output_path="comparison_report.json"):
        self.legacy_path = Path(legacy_path) if legacy_path else None
        self.modern_path = Path(modern_path) if modern_path else None
        self.output_path = Path(output_path)

        # Only load data if paths are provided
        self.legacy_data = None
        self.modern_data = None
        self.report = {"summary": {}, "details": {}}
        
        if self.legacy_path and self.legacy_path.exists():
            self.legacy_data = self._load_json(self.legacy_path)
        
        if self.modern_path and self.modern_path.exists():
            self.modern_data = self._load_json(self.modern_path)

    def _load_json(self, path: Path):
        if not path.exists():
            raise FileNotFoundError(f"JSON file not found: {path}")
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _text_similarity(self, text1, text2):
        """Return a similarity ratio between 0 and 1."""
        return SequenceMatcher(None, text1.strip().lower(), text2.strip().lower()).ratio()

    def _match_elements(self, legacy_elements, modern_elements):
        """Match elements based on text (fuzzy), ID, and other attributes."""
        # First try to match by ID if available
        matched_pairs = []
        unmatched_legacy = []
        unmatched_modern = list(modern_elements)
        
        for le in legacy_elements:
            le_id = le.get("id")
            if le_id:
                # Try to find exact ID match
                for me in unmatched_modern:
                    if me.get("id") == le_id:
                        matched_pairs.append((le, me))
                        unmatched_modern.remove(me)
                        break
                else:
                    unmatched_legacy.append(le)
            else:
                unmatched_legacy.append(le)
        
        # For remaining unmatched elements, try text similarity
        for le in unmatched_legacy[:]:  # Copy to avoid modifying during iteration
            best_match = None
            best_score = 0
            for me in unmatched_modern[:]:
                score = self._text_similarity(le.get("text", ""), me.get("text", ""))
                if score > best_score:
                    best_score = score
                    best_match = me
            if best_score >= 0.6:  # Lower threshold for better matching
                matched_pairs.append((le, best_match))
                unmatched_legacy.remove(le)
                unmatched_modern.remove(best_match)
        
        # Calculate missing and extra
        missing_in_modern = [el.get("text", "") for el in unmatched_legacy]
        extra_in_modern = [el.get("text", "") for el in unmatched_modern]

        return missing_in_modern, extra_in_modern, matched_pairs

    def _compare_attributes(self, legacy_el, modern_el, attributes=("class", "id", "role", "aria-label")):
        differences = {}
        for attr in attributes:
            legacy_val = legacy_el.get("attributes", {}).get(attr)
            modern_val = modern_el.get("attributes", {}).get(attr)
            if legacy_val != modern_val:
                differences[attr] = {"legacy": legacy_val, "modern": modern_val}
        return differences

    def _compare_iframes(self, legacy_iframes, modern_iframes):
        """Recursively compare iframe contents."""
        iframe_report = {}
        for index, (l_iframe, m_iframe) in enumerate(zip(legacy_iframes, modern_iframes), start=1):
            iframe_comparator = UIComparator()
            iframe_comparator.legacy_data = l_iframe
            iframe_comparator.modern_data = m_iframe
            iframe_comparator.compare()
            iframe_report[f"iframe_{index}"] = iframe_comparator.report
        return iframe_report

    def compare_ui_elements(self, legacy_data, modern_data):
        """Compare UI elements from two datasets and return comparison results."""
        # Store the data for comparison
        self.legacy_data = legacy_data
        self.modern_data = modern_data
        
        # Initialize comparison result structure
        comparison_result = {
            "summary": {
                "total_elements_compared": 0,
                "mismatching_elements": 0,
                "overall_similarity": 0.0
            },
            "detailed_comparison": {}
        }
        
        # Compare each element type
        total_elements = 0
        mismatching_elements = 0
        
        for element_type in legacy_data.get("ui_elements", {}):
            legacy_elements = legacy_data["ui_elements"][element_type]
            modern_elements = modern_data.get("ui_elements", {}).get(element_type, [])
            
            if isinstance(legacy_elements, list) and isinstance(modern_elements, list):
                total_elements += max(len(legacy_elements), len(modern_elements))
                
                # Compare elements
                missing, extra, matched = self._match_elements(legacy_elements, modern_elements)
                
                # Check for mismatches
                has_mismatches = len(missing) > 0 or len(extra) > 0
                
                # Compare attributes of matched elements
                differences = []
                for le, me in matched:
                    attr_diff = self._compare_attributes(le, me)
                    if attr_diff:
                        differences.append({
                            "type": "attribute_change",
                            "element_id": le.get("id", "unknown"),
                            "differences": attr_diff,
                            "severity": "medium"
                        })
                
                # Add size/position differences
                for le, me in matched:
                    if le.get("position") != me.get("position"):
                        differences.append({
                            "type": "size_change",
                            "element_id": le.get("id", "unknown"),
                            "differences": {
                                "position": {
                                    "legacy": le.get("position"),
                                    "modern": me.get("position")
                                }
                            },
                            "severity": "low"
                        })
                
                # Add text differences
                for le, me in matched:
                    if le.get("text") != me.get("text"):
                        differences.append({
                            "type": "text_change",
                            "element_id": le.get("id", "unknown"),
                            "differences": {
                                "text": {
                                    "legacy": le.get("text"),
                                    "modern": me.get("text")
                                }
                            },
                            "severity": "medium"
                        })
                

                
                if has_mismatches or differences:
                    mismatching_elements += 1
                    status = "mismatch"
                else:
                    status = "match"
                
                comparison_result["detailed_comparison"][element_type] = {
                    "status": status,
                    "differences": differences,
                    "missing_in_modern": missing,
                    "extra_in_modern": extra
                }
        
        # Calculate overall similarity
        if total_elements > 0:
            similarity = (total_elements - mismatching_elements) / total_elements
        else:
            similarity = 1.0
        
        comparison_result["summary"]["total_elements_compared"] = total_elements
        comparison_result["summary"]["mismatching_elements"] = mismatching_elements
        comparison_result["summary"]["overall_similarity"] = similarity
        
        return comparison_result

    def compare(self):
        """Main comparison method."""
        all_keys = set(self.legacy_data.keys()) | set(self.modern_data.keys())
        summary = {
            "missing_elements": 0,
            "extra_elements": 0,
            "attribute_mismatches": 0
        }

        for key in all_keys:
            legacy_elements = self.legacy_data.get(key, [])
            modern_elements = self.modern_data.get(key, [])

            if isinstance(legacy_elements, list) and isinstance(modern_elements, list):
                missing, extra, matched = self._match_elements(legacy_elements, modern_elements)

                # Attribute mismatches for matched elements
                attr_mismatches = []
                for le, me in matched:
                    diff = self._compare_attributes(le, me)
                    if diff:
                        attr_mismatches.append({
                            "text": le.get("text", ""),
                            "differences": diff
                        })

                self.report["details"][key] = {
                    "missing_in_modern": missing,
                    "extra_in_modern": extra,
                    "attribute_mismatches": attr_mismatches
                }

                summary["missing_elements"] += len(missing)
                summary["extra_elements"] += len(extra)
                summary["attribute_mismatches"] += len(attr_mismatches)

            # Handle iframes recursively
            if key == "iframes" and isinstance(legacy_elements, list) and isinstance(modern_elements, list):
                self.report["details"]["iframes"] = self._compare_iframes(legacy_elements, modern_elements)

        self.report["summary"] = summary

        with open(self.output_path, "w", encoding="utf-8") as f:
            json.dump(self.report, f, indent=2)

        return self.report

if __name__ == "__main__":
    comparator = UIComparator()
    report = comparator.compare()
    print(json.dumps(report, indent=2))
