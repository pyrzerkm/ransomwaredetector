"""
Risk Scoring Module
Computes ransomware risk scores based on behavioral features.
"""

from typing import Dict


class RiskScorer:
    """Computes ransomware risk scores from behavioral features."""
    
    def __init__(self):
        """Initialize risk scorer with default weights."""
        # Weights for different indicators
        self.weights = {
            'high_event_rate': 0.3,
            'high_rename_ratio': 0.25,
            'high_modify_ratio': 0.2,
            'bulk_operations': 0.15,
            'unique_file_ratio': 0.1
        }
        
        # Thresholds (tunable)
        self.thresholds = {
            'high_event_rate': 10.0,  # events per second
            'high_rename_ratio': 0.3,  # 30% of events are renames
            'high_modify_ratio': 0.5,  # 50% of events are modifications
            'bulk_operations': 20,  # total events in window
            'unique_file_ratio': 0.8  # 80% of events affect unique files
        }
    
    def compute_score(self, features: Dict) -> float:
        """
        Compute ransomware risk score (0-1 range).
        
        Args:
            features: Dictionary of behavioral features
            
        Returns:
            Risk score between 0.0 and 1.0
        """
        score = 0.0
        
        # High event rate indicator
        if features['events_per_second'] >= self.thresholds['high_event_rate']:
            score += self.weights['high_event_rate']
        elif features['events_per_second'] > 0:
            # Partial score for moderate event rates
            ratio = min(1.0, features['events_per_second'] / self.thresholds['high_event_rate'])
            score += self.weights['high_event_rate'] * ratio
        
        # High rename ratio indicator (ransomware often renames files)
        if features['rename_ratio'] >= self.thresholds['high_rename_ratio']:
            score += self.weights['high_rename_ratio']
        elif features['rename_ratio'] > 0:
            ratio = min(1.0, features['rename_ratio'] / self.thresholds['high_rename_ratio'])
            score += self.weights['high_rename_ratio'] * ratio
        
        # High modify ratio indicator
        if features['modify_ratio'] >= self.thresholds['high_modify_ratio']:
            score += self.weights['high_modify_ratio']
        elif features['modify_ratio'] > 0:
            ratio = min(1.0, features['modify_ratio'] / self.thresholds['high_modify_ratio'])
            score += self.weights['high_modify_ratio'] * ratio
        
        # Bulk operations indicator
        if features['total_events'] >= self.thresholds['bulk_operations']:
            score += self.weights['bulk_operations']
        elif features['total_events'] > 0:
            ratio = min(1.0, features['total_events'] / self.thresholds['bulk_operations'])
            score += self.weights['bulk_operations'] * ratio
        
        # Unique file ratio (many unique files affected)
        if features['total_events'] > 0:
            unique_ratio = features['unique_file_count'] / features['total_events']
            if unique_ratio >= self.thresholds['unique_file_ratio']:
                score += self.weights['unique_file_ratio']
            elif unique_ratio > 0:
                ratio = min(1.0, unique_ratio / self.thresholds['unique_file_ratio'])
                score += self.weights['unique_file_ratio'] * ratio
        
        # Ensure score is between 0 and 1
        return min(1.0, max(0.0, score))
    
    def should_alert(self, score: float, threshold: float = 0.5) -> bool:
        """
        Determine if an alert should be triggered.
        
        Args:
            score: Risk score
            threshold: Alert threshold (default 0.5)
            
        Returns:
            True if alert should be triggered
        """
        return score >= threshold




