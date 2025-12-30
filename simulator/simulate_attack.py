"""
Ransomware Attack Simulator
Safely simulates ransomware-like behavior (bulk modify + rename operations).
"""

import os
import time
import random
from pathlib import Path
from datetime import datetime


def simulate_attack_behavior(target_dir: str, duration_seconds: int = 30,
                             files_per_burst: int = 50, burst_interval: float = 2.0):
    """
    Simulate ransomware-like attack behavior.
    
    This SAFELY simulates ransomware behavior by:
    - Creating many files quickly
    - Renaming files in bulk
    - Modifying files in bulk
    
    Args:
        target_dir: Directory to create files in
        duration_seconds: How long to run simulation
        files_per_burst: Number of files to process per burst
        burst_interval: Seconds between bursts
    """
    target_path = Path(target_dir)
    target_path.mkdir(parents=True, exist_ok=True)
    
    print(f"[*] Starting attack behavior simulation")
    print(f"    Target: {target_dir}")
    print(f"    Duration: {duration_seconds} seconds")
    print(f"    Files per burst: {files_per_burst}")
    print(f"    WARNING: This simulates ransomware behavior!")
    
    start_time = time.time()
    file_count = 0
    
    # First, create some initial files
    print("[*] Phase 1: Creating initial files...")
    for i in range(20):
        filename = f"target_file_{i}.txt"
        filepath = target_path / filename
        with open(filepath, 'w') as f:
            f.write(f"Original content - {datetime.now().isoformat()}\n")
        file_count += 1
    
    time.sleep(1)
    
    # Attack phase: Bulk operations
    print("[*] Phase 2: Simulating attack (bulk modify + rename)...")
    burst_count = 0
    
    while time.time() - start_time < duration_seconds:
        burst_count += 1
        print(f"[*] Burst #{burst_count} starting...")
        
        # Get existing files
        existing_files = list(target_path.glob("*.txt"))
        
        if len(existing_files) < files_per_burst:
            # Create more files if needed
            for i in range(files_per_burst - len(existing_files)):
                filename = f"target_file_{file_count}.txt"
                filepath = target_path / filename
                with open(filepath, 'w') as f:
                    f.write(f"Original content - {datetime.now().isoformat()}\n")
                file_count += 1
                existing_files.append(filepath)
        
        # Select files for this burst
        files_to_process = random.sample(existing_files, 
                                        min(files_per_burst, len(existing_files)))
        
        # Bulk modify files (simulating encryption)
        for filepath in files_to_process[:len(files_to_process)//2]:
            try:
                with open(filepath, 'a') as f:
                    f.write(f"ENCRYPTED_DATA_{random.randint(1000, 9999)}\n")
            except Exception as e:
                pass
        
        # Bulk rename files (simulating ransomware extension addition)
        for filepath in files_to_process[len(files_to_process)//2:]:
            try:
                if not filepath.name.endswith('.encrypted'):
                    new_name = filepath.stem + '.encrypted' + filepath.suffix
                    new_path = filepath.parent / new_name
                    filepath.rename(new_path)
            except Exception as e:
                pass
        
        print(f"[*] Burst #{burst_count} complete. Processed {len(files_to_process)} files.")
        
        # Wait before next burst
        time.sleep(burst_interval)
    
    print(f"[*] Attack simulation complete. Total files: {file_count}")


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Ransomware Attack Simulator')
    parser.add_argument('--dir', type=str, default='./monitor_dir',
                       help='Target directory (default: ./monitor_dir)')
    parser.add_argument('--duration', type=int, default=30,
                       help='Duration in seconds (default: 30)')
    parser.add_argument('--files-per-burst', type=int, default=50,
                       help='Files per burst (default: 50)')
    parser.add_argument('--burst-interval', type=float, default=2.0,
                       help='Seconds between bursts (default: 2.0)')
    
    args = parser.parse_args()
    
    simulate_attack_behavior(args.dir, args.duration, 
                           args.files_per_burst, args.burst_interval)


if __name__ == '__main__':
    main()




