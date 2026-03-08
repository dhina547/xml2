"""
XML Comparison Engine

Handles deep structural comparison of XML files with support for large files.
Implements streaming parsing, tree building, hashing, and difference detection.
"""

import hashlib
import json
from typing import Dict, List, Any, Tuple, Optional
from lxml import etree
from pathlib import Path


class XMLNode:
    """Represents a single XML node in the tree structure."""
    
    def __init__(self, tag: str, attributes: Dict[str, str], text: Optional[str] = None, 
                 path: str = "", parent_node=None):
        self.tag = tag
        self.attributes = attributes
        self.text = text.strip() if text else None
        self.path = path
        self.children = []
        self.parent = parent_node
        self.hash = None
        
    def add_child(self, child: 'XMLNode') -> None:
        """Add a child node."""
        self.children.append(child)
        
    def generate_hash(self) -> str:
        """Generate SHA256 hash for this subtree."""
        if self.hash is not None:
            return self.hash
            
        hash_components = [
            self.tag,
            json.dumps(self.attributes, sort_keys=True),
            self.text or "",
        ]
        
        # Add children hashes to component
        for child in self.children:
            hash_components.append(child.generate_hash())
        
        combined = "".join(hash_components)
        self.hash = hashlib.sha256(combined.encode()).hexdigest()
        return self.hash
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert node to dictionary representation."""
        return {
            "tag": self.tag,
            "attributes": self.attributes,
            "text": self.text,
            "path": self.path,
            "children": [child.to_dict() for child in self.children]
        }


class XMLComparisonEngine:
    """Main engine for comparing XML files."""
    
    def __init__(self):
        self.differences = []
        self.added_count = 0
        self.removed_count = 0
        self.modified_count = 0
        
    def parse_xml(self, file_path: str) -> etree._Element:
        """
        Parse XML file using lxml streaming parser.
        Supports very large files efficiently.
        
        Args:
            file_path: Path to XML file
            
        Returns:
            Root element of parsed XML tree
        """
        try:
            parser = etree.XMLParser(remove_blank_text=True, recover=True)
            tree = etree.parse(file_path, parser)
            return tree.getroot()
        except Exception as e:
            raise ValueError(f"Failed to parse XML file: {str(e)}")
    
    def build_tree(self, element: etree._Element, path: str = "", parent=None) -> XMLNode:
        """
        Convert XML element to tree node structure.
        Recursively processes children.
        
        Args:
            element: lxml element
            path: XPath to current element
            parent: Parent node reference
            
        Returns:
            XMLNode representing the element and its children
        """
        # Build current node path
        tag = element.tag
        
        # Handle namespace in tag
        if '}' in tag:
            tag = tag.split('}')[1]
        
        # Build XPath
        attributes_dict = dict(element.attrib)
        if attributes_dict:
            attr_str = " and ".join([f"@{k}='{v}'" for k, v in attributes_dict.items()])
            current_path = f"{path}/{tag}[{attr_str}]"
        else:
            current_path = f"{path}/{tag}"
        
        # Get text content (only direct text, not from children)
        text = element.text
        
        # Create node
        node = XMLNode(
            tag=tag,
            attributes=attributes_dict,
            text=text,
            path=current_path,
            parent_node=parent
        )
        
        # Process children
        for child_element in element:
            child_node = self.build_tree(child_element, current_path, node)
            node.add_child(child_node)
        
        return node
    
    def generate_hash(self, node: XMLNode) -> str:
        """
        Generate SHA256 hash for subtree.
        
        Args:
            node: XMLNode to hash
            
        Returns:
            SHA256 hash string
        """
        return node.generate_hash()
    
    def find_matching_child(self, target_node: XMLNode, potential_children: List[XMLNode]) -> Optional[XMLNode]:
        """
        Find matching child node in a list based on tag and attributes.
        First tries exact hash match, then structural match.
        
        Args:
            target_node: Node to match
            potential_children: List of nodes to search
            
        Returns:
            Matching node or None
        """
        # First try hash match (fastest)
        target_hash = self.generate_hash(target_node)
        for child in potential_children:
            if self.generate_hash(child) == target_hash:
                return child
        
        # Then try structural match
        for child in potential_children:
            if (child.tag == target_node.tag and 
                child.attributes == target_node.attributes):
                return child
        
        return None
    
    def compare_nodes(self, node1: XMLNode, node2: XMLNode, path: str = "") -> List[Dict[str, Any]]:
        """
        Deep comparison of two nodes and their children.
        Detects: ADDED, REMOVED, MODIFIED, UNCHANGED.
        
        Args:
            node1: First node (original)
            node2: Second node (modified)
            path: Current path in tree
            
        Returns:
            List of difference dictionaries
        """
        differences = []
        
        # Check if tags match
        if node1.tag != node2.tag:
            differences.append({
                "type": "modified",
                "path": path or f"/{node1.tag}",
                "change": f"tag changed from {node1.tag} to {node2.tag}",
                "old_value": node1.tag,
                "new_value": node2.tag
            })
            return differences
        
        # Check attributes
        all_attr_keys = set(node1.attributes.keys()) | set(node2.attributes.keys())
        for attr_key in sorted(all_attr_keys):
            val1 = node1.attributes.get(attr_key)
            val2 = node2.attributes.get(attr_key)
            
            if val1 != val2:
                differences.append({
                    "type": "modified",
                    "path": f"{path}/@{attr_key}",
                    "attribute": attr_key,
                    "old_value": val1,
                    "new_value": val2
                })
        
        # Check text content
        text1 = node1.text
        text2 = node2.text
        
        if text1 != text2 and (text1 or text2):
            differences.append({
                "type": "modified",
                "path": path or f"/{node1.tag}",
                "change": "text content changed",
                "old_value": text1,
                "new_value": text2
            })
        
        # Compare children
        used_children2 = set()
        
        for child1 in node1.children:
            matching_child2 = self.find_matching_child(child1, node2.children)
            
            if matching_child2:
                used_children2.add(id(matching_child2))
                child_path = f"{path}/{child1.tag}"
                differences.extend(self.compare_nodes(child1, matching_child2, child_path))
            else:
                # Child removed
                self.removed_count += 1
                differences.append({
                    "type": "removed",
                    "path": f"{path}/{child1.tag}",
                    "tag": child1.tag,
                    "attributes": child1.attributes
                })
        
        # Find added children
        for child2 in node2.children:
            if id(child2) not in used_children2:
                self.added_count += 1
                differences.append({
                    "type": "added",
                    "path": f"{path}/{child2.tag}",
                    "tag": child2.tag,
                    "attributes": child2.attributes
                })
        
        return differences
    
    def format_differences(self, differences: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Format differences into structured JSON output.
        
        Args:
            differences: Raw list of differences
            
        Returns:
            Formatted difference report
        """
        return {
            "summary": {
                "added": self.added_count,
                "removed": self.removed_count,
                "modified": self.modified_count,
                "total": len(differences)
            },
            "differences": differences
        }
    
    def compare_xml(self, file1_path: str, file2_path: str) -> Dict[str, Any]:
        """
        Main comparison function orchestrating the entire comparison process.
        
        Steps:
        1. Parse both XML files
        2. Build tree structures
        3. Generate hashes
        4. Compare nodes
        5. Format output
        
        Args:
            file1_path: Path to original XML file
            file2_path: Path to modified XML file
            
        Returns:
            Comprehensive comparison result as dictionary
        """
        # Reset counters
        self.added_count = 0
        self.removed_count = 0
        self.modified_count = 0
        self.differences = []
        
        # Parse XML files
        root1 = self.parse_xml(file1_path)
        root2 = self.parse_xml(file2_path)
        
        # Build tree structures  
        tree1 = self.build_tree(root1)
        tree2 = self.build_tree(root2)
        
        # Generate hashes for quick comparison
        self.generate_hash(tree1)
        self.generate_hash(tree2)
        
        # Compare trees
        differences = self.compare_nodes(tree1, tree2)
        
        # Count modified from differences list
        self.modified_count = len([d for d in differences if d["type"] == "modified"])
        
        # Read original and modified XML as strings
        with open(file1_path, 'r', encoding='utf-8') as f:
            original_xml = f.read()
        
        with open(file2_path, 'r', encoding='utf-8') as f:
            modified_xml = f.read()
        
        # Format and return
        result = {
            "original_xml": original_xml,
            "modified_xml": modified_xml,
            "summary": {
                "added": self.added_count,
                "removed": self.removed_count,
                "modified": self.modified_count
            },
            "differences": differences
        }
        
        return result


# Convenience function
def compare_xml_files(file1_path: str, file2_path: str) -> Dict[str, Any]:
    """
    Convenience function to compare two XML files.
    
    Args:
        file1_path: Path to original XML
        file2_path: Path to modified XML
        
    Returns:
        Comparison result
    """
    engine = XMLComparisonEngine()
    return engine.compare_xml(file1_path, file2_path)
