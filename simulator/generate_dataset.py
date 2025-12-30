"""
Dataset Generator
Generates labeled dataset by running simulations with the agent.
"""

import os
import sys
import time
import subprocess
import json
from pathlib import Path
from datetime import datetime


def run_agent_with_simulation(monitor_dir: str, log_file: str, 
                             simulation_script: str, simulation_args: list,
                             agent_window: int = 5, duration: int = 60):
    """
    Run agent while executing a simulation.
    
    Args:
        monitor_dir: Directory to monitor
        log_file: Path to agent log file
        simulation_script: Path to simulation script
        simulation_args: Arguments for simulation script
        agent_window: Agent window size
        duration: Simulation duration
    """
    # Clean monitor directory
    monitor_path = Path(monitor_dir)
    if monitor_path.exists():
        for f in monitor_path.glob("*"):
            if f.is_file():
                f.unlink()
    
    # Start agent in background
    agent_cmd = [
        sys.executable, 
        "../agent/detector_agent.py",
        "--path", monitor_dir,
        "--window", str(agent_window),
        "--log", log_file
    ]
    
    print(f"[*] Starting agent: {' '.join(agent_cmd)}")
    agent_process = subprocess.Popen(
        agent_cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd=Path(__file__).parent
    )
    
    # Wait a bit for agent to start
    time.sleep(2)
    
    # Run simulation
    sim_cmd = [sys.executable, simulation_script] + simulation_args
    print(f"[*] Running simulation: {' '.join(sim_cmd)}")
    sim_process = subprocess.Popen(
        sim_cmd,
        cwd=Path(__file__).parent
    )
    
    # Wait for simulation to complete
    sim_process.wait()
    
    # Wait a bit more for agent to process final window
    time.sleep(agent_window + 2)
    
    # Stop agent
    agent_process.terminate()
    agent_process.wait()
    
    print(f"[*] Agent stopped. Log saved to: {log_file}")


def label_dataset(log_file: str, output_file: str, label: int):
    """
    Label dataset entries.
    
    Args:
        log_file: Input log file (JSON)
        output_file: Output CSV file with labels
        label: Label value (0=normal, 1=attack)
    """
    import csv
    
    # Read JSON log
    with open(log_file, 'r') as f:
        data = json.load(f)
    
    # Add label and write to CSV
    with open(output_file, 'w', newline='') as f:
        if data:
            fieldnames = list(data[0].keys()) + ['label']
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            
            for row in data:
                row['label'] = label
                writer.writerow(row)
    
    print(f"[*] Labeled {len(data)} entries with label={label}")


def generate_dataset(output_file: str = "../data/sample_dataset.csv",
                    monitor_dir: str = "./monitor_dir",
                    normal_duration: int = 60,
                    attack_duration: int = 30):
    """
    Generate complete labeled dataset.
    
    Args:
        output_file: Output dataset file
        monitor_dir: Directory to monitor
        normal_duration: Normal simulation duration
        attack_duration: Attack simulation duration
    """
    print("=" * 60)
    print("DATASET GENERATION")
    print("=" * 60)
    
    # Create output directory
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Generate normal behavior data
    print("\n[*] Generating normal behavior data...")
    normal_log = "../data/normal_log.json"
    run_agent_with_simulation(
        monitor_dir,
        normal_log,
        "simulate_normal.py",
        ["--dir", monitor_dir, "--duration", str(normal_duration)],
        duration=normal_duration
    )
    
    # Generate attack behavior data
    print("\n[*] Generating attack behavior data...")
    attack_log = "../data/attack_log.json"
    run_agent_with_simulation(
        monitor_dir,
        attack_log,
        "simulate_attack.py",
        ["--dir", monitor_dir, "--duration", str(attack_duration)],
        duration=attack_duration
    )
    
    # Combine and label datasets
    print("\n[*] Combining and labeling datasets...")
    
    import csv
    import json
    
    all_data = []
    
    # Read normal data
    if Path(normal_log).exists():
        with open(normal_log, 'r') as f:
            normal_data = json.load(f)
            for row in normal_data:
                row['label'] = 0
                all_data.append(row)
    
    # Read attack data
    if Path(attack_log).exists():
        with open(attack_log, 'r') as f:
            attack_data = json.load(f)
            for row in attack_data:
                row['label'] = 1
                all_data.append(row)
    
    # Write combined dataset
    if all_data:
        with open(output_file, 'w', newline='') as f:
            fieldnames = list(all_data[0].keys())
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(all_data)
        
        print(f"[*] Dataset generated: {output_file}")
        print(f"    Total entries: {len(all_data)}")
        print(f"    Normal (0): {sum(1 for r in all_data if r['label'] == 0)}")
        print(f"    Attack (1): {sum(1 for r in all_data if r['label'] == 1)}")
    else:
        print("[!] No data generated!")


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Dataset Generator')
    parser.add_argument('--output', type=str, default='../data/sample_dataset.csv',
                       help='Output dataset file')
    parser.add_argument('--monitor-dir', type=str, default='./monitor_dir',
                       help='Monitor directory')
    parser.add_argument('--normal-duration', type=int, default=60,
                       help='Normal simulation duration')
    parser.add_argument('--attack-duration', type=int, default=30,
                       help='Attack simulation duration')
    
    args = parser.parse_args()
    
    generate_dataset(
        args.output,
        args.monitor_dir,
        args.normal_duration,
        args.attack_duration
    )


if __name__ == '__main__':
    main()




