"""
Cross-Reference Manager for Documentation Portal.

This module provides high-level management of cross-references,
including automatic updates, batch processing, and integration
with the documentation portal.
"""

import json
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime

from .models import DocumentationInventory
from .cross_references import CrossReferenceSystem
from .portal import DocumentationPortal


class CrossReferenceManager:
    """
    High-level manager for cross-reference operations.
    
    Provides batch processing, automatic updates, and integration
    with the documentation portal system.
    """
    
    def __init__(self, base_path: str = "docs", cache_file: str = "cross_refs_cache.json"):
        """
        Initialize the cross-reference manager.
        
        Args:
            base_path: Base directory for documentation
            cache_file: File to cache cross-reference data
        """
        self.base_path = Path(base_path)
        self.cache_file = Path(cache_file)
        self.inventory: Optional[DocumentationInventory] = None
        self.cross_ref_system: Optional[CrossReferenceSystem] = None
        self.portal: Optional[DocumentationPortal] = None
        
    def initialize(self, inventory: DocumentationInventory) -> Dict[str, Any]:
        """
        Initialize the manager with a documentation inventory.
        
        Args:
            inventory: Documentation inventory
            
        Returns:
            Initialization report
        """
        self.inventory = inventory
        self.cross_ref_system = CrossReferenceSystem(inventory, str(self.base_path))
        self.portal = DocumentationPortal(str(self.base_path), inventory)
        
        # Analyze all documents
        analysis_report = self.cross_ref_system.analyze_all_documents()
        
        # Cache the results
        self._save_cache()
        
        return {
            'status': 'initialized',
            'timestamp': datetime.now().isoformat(),
            'analysis_report': analysis_report
        }
    
    def update_document_references(self, document_path: str) -> Dict[str, Any]:
        """
        Update cross-references for a specific document.
        
        Args:
            document_path: Path to the document to update
            
        Returns:
            Update report
        """
        if not self.cross_ref_system:
            raise ValueError("Manager not initialized. Call initialize() first.")
        
        # Re-analyze the specific document
        doc_info = None
        for doc in self.inventory.get_all_documents():
            if doc.path == document_path:
                doc_info = doc
                break
        
        if not doc_info:
            return {'status': 'error', 'message': f'Document not found: {document_path}'}
        
        # Re-analyze all documents (for now - could be optimized)
        analysis_report = self.cross_ref_system.analyze_all_documents()
        
        # Update cache
        self._save_cache()
        
        return {
            'status': 'updated',
            'document': document_path,
            'timestamp': datetime.now().isoformat(),
            'cross_references': len(self.cross_ref_system.get_cross_references(document_path)),
            'backlinks': len(self.cross_ref_system.get_backlinks(document_path)),
            'related_documents': len(self.cross_ref_system.get_related_documents(document_path))
        }
    
    def generate_cross_reference_report(self) -> Dict[str, Any]:
        """
        Generate a comprehensive cross-reference report.
        
        Returns:
            Detailed report of all cross-references
        """
        if not self.cross_ref_system:
            raise ValueError("Manager not initialized. Call initialize() first.")
        
        all_docs = self.inventory.get_all_documents()
        
        # Collect statistics
        total_explicit_refs = 0
        total_implicit_refs = 0
        total_backlinks = 0
        documents_with_refs = 0
        documents_with_backlinks = 0
        
        document_stats = []
        
        for doc in all_docs:
            cross_refs = self.cross_ref_system.get_cross_references(doc.path)
            backlinks = self.cross_ref_system.get_backlinks(doc.path)
            related = self.cross_ref_system.get_related_documents(doc.path)
            
            explicit_refs = [ref for ref in cross_refs if ref.reference_type == 'explicit']
            implicit_refs = [ref for ref in cross_refs if ref.reference_type == 'implicit']
            
            total_explicit_refs += len(explicit_refs)
            total_implicit_refs += len(implicit_refs)
            total_backlinks += len(backlinks)
            
            if cross_refs:
                documents_with_refs += 1
            if backlinks:
                documents_with_backlinks += 1
            
            document_stats.append({
                'path': doc.path,
                'title': doc.title,
                'category': doc.category.value,
                'explicit_references': len(explicit_refs),
                'implicit_references': len(implicit_refs),
                'backlinks': len(backlinks),
                'related_documents': len(related),
                'connectivity_score': len(cross_refs) + len(backlinks) + len(related)
            })
        
        # Sort by connectivity score
        document_stats.sort(key=lambda x: x['connectivity_score'], reverse=True)
        
        return {
            'summary': {
                'total_documents': len(all_docs),
                'total_explicit_references': total_explicit_refs,
                'total_implicit_references': total_implicit_refs,
                'total_backlinks': total_backlinks,
                'documents_with_references': documents_with_refs,
                'documents_with_backlinks': documents_with_backlinks,
                'average_connectivity': sum(doc['connectivity_score'] for doc in document_stats) / len(document_stats) if document_stats else 0
            },
            'document_statistics': document_stats,
            'generated_at': datetime.now().isoformat()
        }
    
    def export_cross_reference_graph(self) -> Dict[str, Any]:
        """
        Export cross-reference data as a graph structure.
        
        Returns:
            Graph data suitable for visualization
        """
        if not self.cross_ref_system:
            raise ValueError("Manager not initialized. Call initialize() first.")
        
        nodes = []
        edges = []
        
        all_docs = self.inventory.get_all_documents()
        
        # Create nodes
        for doc in all_docs:
            cross_refs = self.cross_ref_system.get_cross_references(doc.path)
            backlinks = self.cross_ref_system.get_backlinks(doc.path)
            related = self.cross_ref_system.get_related_documents(doc.path)
            
            nodes.append({
                'id': doc.path,
                'label': doc.title,
                'category': doc.category.value,
                'type': doc.doc_type.value,
                'size': len(cross_refs) + len(backlinks) + len(related),
                'metadata': {
                    'last_modified': doc.last_modified.isoformat(),
                    'file_size': doc.size
                }
            })
        
        # Create edges
        edge_id = 0
        for doc in all_docs:
            cross_refs = self.cross_ref_system.get_cross_references(doc.path)
            
            for ref in cross_refs:
                edges.append({
                    'id': edge_id,
                    'source': doc.path,
                    'target': ref.target_path,
                    'type': ref.reference_type,
                    'weight': ref.confidence,
                    'bidirectional': ref.bidirectional
                })
                edge_id += 1
        
        return {
            'nodes': nodes,
            'edges': edges,
            'metadata': {
                'total_nodes': len(nodes),
                'total_edges': len(edges),
                'generated_at': datetime.now().isoformat()
            }
        }
    
    def generate_enhanced_documents(self, output_dir: str) -> Dict[str, Any]:
        """
        Generate enhanced versions of documents with cross-references.
        
        Args:
            output_dir: Directory to save enhanced documents
            
        Returns:
            Generation report
        """
        if not self.cross_ref_system or not self.portal:
            raise ValueError("Manager not initialized. Call initialize() first.")
        
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        generated_files = []
        all_docs = self.inventory.get_all_documents()
        
        for doc in all_docs:
            try:
                # Read original content
                doc_path = Path(doc.path)
                if not doc_path.exists():
                    continue
                
                with open(doc_path, 'r', encoding='utf-8') as f:
                    original_content = f.read()
                
                # Generate cross-reference section
                cross_ref_content = self.cross_ref_system.generate_cross_reference_markdown(doc.path)
                
                # Combine content
                enhanced_content = original_content
                if cross_ref_content:
                    enhanced_content += "\n" + cross_ref_content
                
                # Save enhanced document
                output_file = output_path / doc_path.name
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(enhanced_content)
                
                generated_files.append(str(output_file))
                
            except Exception as e:
                print(f"Warning: Could not enhance {doc.path}: {e}")
        
        return {
            'status': 'completed',
            'output_directory': str(output_path),
            'generated_files': generated_files,
            'total_enhanced': len(generated_files),
            'timestamp': datetime.now().isoformat()
        }
    
    def _save_cache(self):
        """Save cross-reference data to cache file."""
        if not self.cross_ref_system:
            return
        
        cache_data = {
            'timestamp': datetime.now().isoformat(),
            'cross_reference_data': self.cross_ref_system.export_cross_reference_data()
        }
        
        with open(self.cache_file, 'w', encoding='utf-8') as f:
            json.dump(cache_data, f, indent=2, ensure_ascii=False)
    
    def _load_cache(self) -> bool:
        """Load cross-reference data from cache file."""
        if not self.cache_file.exists():
            return False
        
        try:
            with open(self.cache_file, 'r', encoding='utf-8') as f:
                cache_data = json.load(f)
            
            # TODO: Implement cache loading logic
            # This would restore the cross-reference system state
            return True
            
        except Exception as e:
            print(f"Warning: Could not load cache: {e}")
            return False
    
    def get_document_suggestions(self, document_path: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Get document suggestions for a specific document.
        
        Args:
            document_path: Path to the document
            limit: Maximum number of suggestions
            
        Returns:
            List of suggested documents
        """
        if not self.cross_ref_system:
            raise ValueError("Manager not initialized. Call initialize() first.")
        
        related_docs = self.cross_ref_system.get_related_documents(document_path)
        
        suggestions = []
        for rel_doc in related_docs[:limit]:
            suggestions.append({
                'path': rel_doc.path,
                'title': rel_doc.title,
                'similarity_score': rel_doc.similarity_score,
                'relationship_type': rel_doc.relationship_type,
                'shared_keywords': rel_doc.shared_keywords[:5],  # Top 5 keywords
                'reason': f"Similar content ({rel_doc.similarity_score:.2f} similarity)"
            })
        
        return suggestions