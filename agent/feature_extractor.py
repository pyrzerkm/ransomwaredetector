"""
Feature Extractor Module
Extracts behavioral features from file system events within time windows.
"""

from collections import defaultdict
from typing import Dict, List
from datetime import datetime, timedelta


class FeatureExtractor:
    """Extracts behavioral features from file system events."""
    
    def __init__(self, window_size_seconds: int = 5):
        """
        Initialize feature extractor.
        
        Args:
            window_size_seconds: Size of sliding time window in seconds
        """
        self.window_size = timedelta(seconds=window_size_seconds)
        self.events = []  # List of (timestamp, event_type, file_path)
        
    def add_event(self, event_type: str, file_path: str, timestamp: datetime = None):
        """
        Add a file system event.
        
        Args:
            event_type: Type of event (created, modified, deleted, moved)
            file_path: Path to the file
            timestamp: Event timestamp (defaults to now)
        """
        if timestamp is None:
            timestamp = datetime.now()
        self.events.append((timestamp, event_type, file_path))
        
    def extract_features(self, current_time: datetime = None) -> Dict:
        """
        Extract features for the current time window.
        
        Args:
            current_time: Current time (defaults to now)
            
        Returns:
            Dictionary of extracted features
        """
        if current_time is None:
            current_time = datetime.now()
            
        window_start = current_time - self.window_size
        
        # Filter events within the window
        window_events = [
            (ts, evt_type, path) 
            for ts, evt_type, path in self.events 
            if ts >= window_start
        ]
        
        # Count events by type
        event_counts = defaultdict(int)
        unique_files = set()
        
        for _, evt_type, path in window_events:
            event_counts[evt_type] += 1
            unique_files.add(path)
        
        total_events = len(window_events)
        unique_file_count = len(unique_files)
        
        # Calculate ratios
        rename_count = event_counts.get('moved', 0)
        modify_count = event_counts.get('modified', 0)
        create_count = event_counts.get('created', 0)
        delete_count = event_counts.get('deleted', 0)
        
        rename_ratio = rename_count / total_events if total_events > 0 else 0.0
        modify_ratio = modify_count / total_events if total_events > 0 else 0.0
        events_per_second = total_events / self.window_size.total_seconds() if self.window_size.total_seconds() > 0 else 0.0
        
        features = {
            'timestamp': current_time.isoformat(),
            'total_events': total_events,
            'unique_file_count': unique_file_count,
            'create_count': create_count,
            'modify_count': modify_count,
            'delete_count': delete_count,
            'rename_count': rename_count,
            'rename_ratio': rename_ratio,
            'modify_ratio': modify_ratio,
            'events_per_second': events_per_second
        }
        
        return features
    
    def cleanup_old_events(self, current_time: datetime = None):
        """
        Remove events older than the window size to save memory.
        
        Args:
            current_time: Current time (defaults to now)
        """
        if current_time is None:
            current_time = datetime.now()
            
        cutoff_time = current_time - self.window_size - timedelta(seconds=1)
        self.events = [
            (ts, evt_type, path) 
            for ts, evt_type, path in self.events 
            if ts >= cutoff_time
        ]




