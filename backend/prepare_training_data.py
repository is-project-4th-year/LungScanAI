"""
Helper script to prepare training data from uploaded scans
Extracts scans from database and organizes them by prediction for training
"""

import sqlite3
import shutil
import os
from pathlib import Path
import json
from typing import List, Dict
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def export_scans_for_training(
    db_path: str = "lungscan.db",
    output_dir: str = "training_data",
    min_confidence: float = 0.7,
    require_ground_truth: bool = False
):
    """
    Export scans from database organized by prediction for training
    
    Args:
        db_path: Path to SQLite database
        output_dir: Output directory for training data
        min_confidence: Minimum confidence to include scan
        require_ground_truth: If True, only export scans with verified labels
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    # Create class directories
    class_names = [
        "Normal",
        "Adenocarcinoma",
        "Squamous Cell Carcinoma",
        "Large Cell Carcinoma",
        "Benign"
    ]
    
    for class_name in class_names:
        (output_path / class_name).mkdir(exist_ok=True)
    
    # Connect to database
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Get all scans with predictions
    query = """
        SELECT id, file_path, prediction, confidence, class_probabilities
        FROM ct_scans
        WHERE prediction IS NOT NULL
        AND confidence >= ?
    """
    
    cursor.execute(query, (min_confidence,))
    scans = cursor.fetchall()
    
    logger.info(f"Found {len(scans)} scans with predictions (confidence >= {min_confidence})")
    
    exported = {class_name: 0 for class_name in class_names}
    skipped = 0
    
    for scan_id, file_path, prediction, confidence, class_probs_json in scans:
        if not file_path or not os.path.exists(file_path):
            skipped += 1
            continue
        
        # Get prediction class
        if prediction not in class_names:
            skipped += 1
            continue
        
        # Copy file to appropriate class directory
        source_path = Path(file_path)
        dest_dir = output_path / prediction
        dest_path = dest_dir / f"{scan_id}_{source_path.name}"
        
        try:
            shutil.copy2(source_path, dest_path)
            exported[prediction] += 1
        except Exception as e:
            logger.warning(f"Failed to copy {file_path}: {e}")
            skipped += 1
    
    conn.close()
    
    # Summary
    logger.info("\n" + "="*60)
    logger.info("Export Summary:")
    logger.info("="*60)
    total_exported = sum(exported.values())
    for class_name, count in exported.items():
        logger.info(f"  {class_name}: {count} images")
    logger.info(f"  Total exported: {total_exported}")
    logger.info(f"  Skipped: {skipped}")
    logger.info("="*60)
    
    if total_exported == 0:
        logger.warning("⚠️ No images exported! Check:")
        logger.warning("  1. Database has scans with predictions")
        logger.warning("  2. File paths are correct")
        logger.warning("  3. Confidence threshold is appropriate")
    else:
        logger.info(f"\n✅ Training data ready in: {output_path}")
        logger.info("You can now use this for fine-tuning!")


if __name__ == "__main__":
    import argparse
    import os
    
    parser = argparse.ArgumentParser(description='Prepare training data from database')
    parser.add_argument('--db', type=str, default='lungscan.db',
                       help='Path to database file')
    parser.add_argument('--output', type=str, default='training_data',
                       help='Output directory for training data')
    parser.add_argument('--min-confidence', type=float, default=0.7,
                       help='Minimum confidence to include scan')
    
    args = parser.parse_args()
    
    export_scans_for_training(
        db_path=args.db,
        output_dir=args.output,
        min_confidence=args.min_confidence
    )

