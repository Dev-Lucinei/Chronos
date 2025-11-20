#!/usr/bin/env python3
"""
CLI tool for duplication detection and reporting.

This script provides a command-line interface for running duplication analysis
on documentation projects and generating detailed reports.
"""

import argparse
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from agent_tools.documentation.organizer import ContentOrganizer
from agent_tools.documentation.duplication_detector import DuplicationDetector


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Detect and report documentation duplications",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python duplication_cli.py /path/to/project
  python duplication_cli.py . --output report.json
  python duplication_cli.py /project --detailed-report report.md
        """
    )
    
    parser.add_argument(
        'project_path',
        help='Path to the project root directory'
    )
    
    parser.add_argument(
        '--output', '-o',
        help='Output file for JSON report (default: duplication_report.json)',
        default='duplication_report.json'
    )
    
    parser.add_argument(
        '--detailed-report', '-d',
        help='Output file for detailed markdown report'
    )
    
    parser.add_argument(
        '--threshold-exact',
        type=float,
        default=1.0,
        help='Threshold for exact matches (default: 1.0)'
    )
    
    parser.add_argument(
        '--threshold-near-exact',
        type=float,
        default=0.85,
        help='Threshold for near-exact matches (default: 0.85)'
    )
    
    parser.add_argument(
        '--threshold-partial',
        type=float,
        default=0.50,
        help='Threshold for partial matches (default: 0.50)'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose output'
    )
    
    args = parser.parse_args()
    
    # Validate project path
    project_path = Path(args.project_path)
    if not project_path.exists():
        print(f"Error: Project path '{project_path}' does not exist.")
        sys.exit(1)
    
    if not project_path.is_dir():
        print(f"Error: Project path '{project_path}' is not a directory.")
        sys.exit(1)
    
    try:
        # Step 1: Analyze existing documentation
        if args.verbose:
            print(f"📊 Analyzing documentation in: {project_path}")
        
        organizer = ContentOrganizer(str(project_path))
        inventory = organizer.analyze_existing_docs()
        
        if args.verbose:
            print(f"   ✅ Found {inventory.total_files} documents")
            print(f"   📁 Total size: {inventory.total_size:,} bytes")
        
        # Step 2: Run duplication detection
        if args.verbose:
            print("🔍 Running duplication detection...")
        
        detector = DuplicationDetector(str(project_path))
        detector.exact_threshold = args.threshold_exact
        detector.near_exact_threshold = args.threshold_near_exact
        detector.partial_threshold = args.threshold_partial
        
        report = detector.analyze_duplications(inventory)
        
        # Step 3: Display summary
        print("\n" + "="*60)
        print("📋 DUPLICATION ANALYSIS SUMMARY")
        print("="*60)
        print(f"Documents Analyzed: {report.total_documents_analyzed}")
        print(f"Total Duplications: {report.total_duplications_found}")
        print(f"Exact Matches: {len(report.exact_matches)}")
        print(f"Near-Exact Matches (≥{args.threshold_near_exact:.0%}): {len(report.near_exact_matches)}")
        print(f"Partial Matches (≥{args.threshold_partial:.0%}): {len(report.partial_matches)}")
        print(f"Duplication Groups: {len(report.duplication_groups)}")
        print(f"Consolidation Candidates: {len(report.consolidation_candidates)}")
        
        # Step 4: Show consolidation recommendations
        if report.consolidation_candidates:
            print(f"\n🚨 IMMEDIATE CONSOLIDATION RECOMMENDED (≥{args.threshold_near_exact:.0%} similarity)")
            print("-" * 60)
            for i, group in enumerate(report.consolidation_candidates, 1):
                best_doc = group.get_best_document()
                print(f"\nGroup {i} ({group.group_type}):")
                print(f"  Target: {best_doc.path} (Quality: {best_doc.quality_score:.1f})")
                print("  Consolidate:")
                for doc in group.documents:
                    if doc.path != best_doc.path:
                        print(f"    - {doc.path} (Quality: {doc.quality_score:.1f})")
        
        # Step 5: Save JSON report
        output_path = Path(args.output)
        report.save_to_file(str(output_path))
        print(f"\n💾 JSON report saved to: {output_path}")
        
        # Step 6: Generate detailed report if requested
        if args.detailed_report:
            detailed_report = detector.generate_detailed_report(report)
            detailed_path = Path(args.detailed_report)
            
            with open(detailed_path, 'w', encoding='utf-8') as f:
                f.write(detailed_report)
            
            print(f"📄 Detailed report saved to: {detailed_path}")
        
        # Step 7: Show top duplications
        if report.exact_matches or report.near_exact_matches:
            print(f"\n🔍 TOP DUPLICATIONS FOUND")
            print("-" * 60)
            
            # Show exact matches first
            for i, match in enumerate(report.exact_matches[:3], 1):
                print(f"\n{i}. EXACT MATCH ({match.similarity_score:.1%})")
                print(f"   📄 {match.doc1.path}")
                print(f"   📄 {match.doc2.path}")
                if match.line_matches:
                    print(f"   📊 {len(match.line_matches)} matching lines")
            
            # Then show near-exact matches
            for i, match in enumerate(report.near_exact_matches[:3], len(report.exact_matches) + 1):
                print(f"\n{i}. NEAR-EXACT MATCH ({match.similarity_score:.1%})")
                print(f"   📄 {match.doc1.path}")
                print(f"   📄 {match.doc2.path}")
                if match.line_matches:
                    print(f"   📊 {len(match.line_matches)} matching lines")
        
        print(f"\n✅ Analysis complete! Use the reports to guide consolidation efforts.")
        
        # Exit with appropriate code
        if report.consolidation_candidates:
            print(f"\n⚠️  Warning: {len(report.consolidation_candidates)} groups need immediate attention.")
            sys.exit(1)  # Indicate action needed
        else:
            sys.exit(0)  # All good
            
    except Exception as e:
        print(f"\n❌ Error during analysis: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()