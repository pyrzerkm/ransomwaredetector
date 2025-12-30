"""
Ransomware Detection Agent
Main agent that monitors file system and detects ransomware behavior.
"""

import os
import json
import csv
import time
from datetime import datetime
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileCreatedEvent, FileModifiedEvent, FileDeletedEvent, FileMovedEvent

from feature_extractor import FeatureExtractor
from scoring import RiskScorer


class RansomwareDetectorHandler(FileSystemEventHandler):
    """File system event handler for ransomware detection."""
    
    def __init__(self, feature_extractor: FeatureExtractor, scorer: RiskScorer, 
                 alert_threshold: float = 0.5, log_file: str = None):
        """
        Initialize event handler.
        
        Args:
            feature_extractor: Feature extractor instance
            scorer: Risk scorer instance
            alert_threshold: Threshold for triggering alerts
            log_file: Path to log file (CSV or JSON)
        """
        self.feature_extractor = feature_extractor
        self.scorer = scorer
        self.alert_threshold = alert_threshold
        self.log_file = log_file
        self.log_data = []
        self.alert_count = 0
        
    def on_created(self, event: FileCreatedEvent):
        """Handle file creation event."""
        if not event.is_directory:
            self.feature_extractor.add_event('created', event.src_path)
    
    def on_modified(self, event: FileModifiedEvent):
        """Handle file modification event."""
        if not event.is_directory:
            self.feature_extractor.add_event('modified', event.src_path)
    
    def on_deleted(self, event: FileDeletedEvent):
        """Handle file deletion event."""
        if not event.is_directory:
            self.feature_extractor.add_event('deleted', event.src_path)
    
    def on_moved(self, event: FileMovedEvent):
        """Handle file move/rename event."""
        if not event.is_directory:
            self.feature_extractor.add_event('moved', event.dest_path)


class RansomwareDetectorAgent:
    """Main ransomware detection agent."""
    
    def __init__(self, monitor_path: str, window_size: int = 5, 
                 alert_threshold: float = 0.5, log_file: str = None):
        """
        Initialize detection agent.
        
        Args:
            monitor_path: Directory path to monitor
            window_size: Time window size in seconds
            alert_threshold: Risk score threshold for alerts
            log_file: Path to output log file (CSV or JSON)
        """
        self.monitor_path = Path(monitor_path)
        self.window_size = window_size
        self.alert_threshold = alert_threshold
        self.log_file = log_file
        
        self.feature_extractor = FeatureExtractor(window_size_seconds=window_size)
        self.scorer = RiskScorer()
        self.observer = None
        self.handler = None
        self.running = False
        
    def start(self):
        """Start monitoring the directory."""
        if not self.monitor_path.exists():
            raise ValueError(f"Monitor path does not exist: {self.monitor_path}")
        
        self.handler = RansomwareDetectorHandler(
            self.feature_extractor,
            self.scorer,
            self.alert_threshold,
            self.log_file
        )
        
        self.observer = Observer()
        self.observer.schedule(self.handler, str(self.monitor_path), recursive=True)
        self.observer.start()
        self.running = True
        
        print(f"[*] Monitoring started: {self.monitor_path}")
        print(f"[*] Window size: {self.window_size} seconds")
        print(f"[*] Alert threshold: {self.alert_threshold}")
        print(f"[*] Log file: {self.log_file if self.log_file else 'None'}")
        
        try:
            while self.running:
                time.sleep(self.window_size)
                self._process_window()
        except KeyboardInterrupt:
            print("\n[*] Stopping monitor...")
            self.stop()
    
    def _process_window(self):
        """Process current time window and extract features."""
        current_time = datetime.now()
        
        # Extract features
        features = self.feature_extractor.extract_features(current_time)
        
        # Compute risk score
        risk_score = self.scorer.compute_score(features)
        features['risk_score'] = risk_score
        
        # Check for alert
        if self.scorer.should_alert(risk_score, self.alert_threshold):
            self.handler.alert_count += 1
            print(f"\n[!] ALERT #{self.handler.alert_count} - Ransomware behavior detected!")
            print(f"    Risk Score: {risk_score:.3f}")
            print(f"    Timestamp: {features['timestamp']}")
            print(f"    Total Events: {features['total_events']}")
            print(f"    Events/sec: {features['events_per_second']:.2f}")
            print(f"    Rename Ratio: {features['rename_ratio']:.2%}")
            print(f"    Modify Ratio: {features['modify_ratio']:.2%}")
        
        # Log data
        if self.log_file:
            self.handler.log_data.append(features)
            self._save_log()
        
        # Cleanup old events
        self.feature_extractor.cleanup_old_events(current_time)
    
    def _save_log(self):
        """Save log data to file."""
        if not self.log_file or not self.handler.log_data:
            return
        
        log_path = Path(self.log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        if log_path.suffix.lower() == '.json':
            with open(log_path, 'w') as f:
                json.dump(self.handler.log_data, f, indent=2)
        else:  # CSV
            if self.handler.log_data:
                fieldnames = self.handler.log_data[0].keys()
                with open(log_path, 'w', newline='') as f:
                    writer = csv.DictWriter(f, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(self.handler.log_data)
    
    def stop(self):
        """Stop monitoring."""
        self.running = False
        if self.observer:
            self.observer.stop()
            self.observer.join()
        
        # Final log save
        if self.log_file and self.handler:
            self._save_log()
        
        print("[*] Monitor stopped.")


def main():
    """Main entry point for the agent."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Ransomware Detection Agent')
    parser.add_argument('--path', type=str, default='./monitor_dir',
                       help='Directory to monitor (default: ./monitor_dir)')
    parser.add_argument('--window', type=int, default=5,
                       help='Time window size in seconds (default: 5)')
    parser.add_argument('--threshold', type=float, default=0.5,
                       help='Alert threshold (default: 0.5)')
    parser.add_argument('--log', type=str, default=None,
                       help='Log file path (CSV or JSON, default: None)')
    
    args = parser.parse_args()
    
    agent = RansomwareDetectorAgent(
        monitor_path=args.path,
        window_size=args.window,
        alert_threshold=args.threshold,
        log_file=args.log
    )
    
    agent.start()


if __name__ == '__main__':
    main()




