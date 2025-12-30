"""
Normal Behavior Simulator
Simulates normal file system activity patterns.
"""

import os
import time
import random
from pathlib import Path
from datetime import datetime


def simulate_normal_behavior(target_dir: str, duration_seconds: int = 60, 
                            files_per_second: float = 0.5):
    """
    Simulate normal file system behavior.
    
    Args:
        target_dir: Directory to create files in
        duration_seconds: How long to run simulation
        files_per_second: Average files created per second
    """
    target_path = Path(target_dir)
    target_path.mkdir(parents=True, exist_ok=True)
    
    print(f"[*] Starting normal behavior simulation")
    print(f"    Target: {target_dir}")
    print(f"    Duration: {duration_seconds} seconds")
    print(f"    Rate: {files_per_second} files/second")
    
    start_time = time.time()
    file_count = 0
    
    while time.time() - start_time < duration_seconds:
        # Random intervals between file operations
        time.sleep(random.uniform(0.5, 3.0))
        
        # Create a file
        filename = f"normal_file_{file_count}_{int(time.time())}.txt"
        filepath = target_path / filename
        
        try:
            with open(filepath, 'w') as f:
                f.write(f"Normal file content - {datetime.now().isoformat()}\n")
            
            file_count += 1
            
            # Occasionally modify a file (low probability)
            if random.random() < 0.1 and file_count > 5:
                existing_files = list(target_path.glob("normal_file_*.txt"))
                if existing_files:
                    file_to_modify = random.choice(existing_files)
                    with open(file_to_modify, 'a') as f:
                        f.write(f"Modified at {datetime.now().isoformat()}\n")
            
            # Very rarely delete a file
            if random.random() < 0.05 and file_count > 10:
                existing_files = list(target_path.glob("normal_file_*.txt"))
                if existing_files:
                    file_to_delete = random.choice(existing_files)
                    file_to_delete.unlink()
        
        except Exception as e:
            print(f"[!] Error: {e}")
    
    print(f"[*] Normal simulation complete. Created {file_count} files.")


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Normal Behavior Simulator')
    parser.add_argument('--dir', type=str, default='./monitor_dir',
                       help='Target directory (default: ./monitor_dir)')
    parser.add_argument('--duration', type=int, default=60,
                       help='Duration in seconds (default: 60)')
    parser.add_argument('--rate', type=float, default=0.5,
                       help='Files per second (default: 0.5)')
    
    args = parser.parse_args()
    
    simulate_normal_behavior(args.dir, args.duration, args.rate)


if __name__ == '__main__':
    main()




