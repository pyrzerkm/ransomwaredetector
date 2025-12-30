"""
ROC Curve Analysis
Performs ROC curve analysis and calculates AUC for ransomware detection.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.metrics import roc_curve, auc, roc_auc_score
from pathlib import Path


def load_dataset(dataset_path: str):
    """
    Load labeled dataset.
    
    Args:
        dataset_path: Path to CSV dataset file
        
    Returns:
        DataFrame with features and labels
    """
    df = pd.read_csv(dataset_path)
    return df


def calculate_roc_curve(y_true, y_scores):
    """
    Calculate ROC curve metrics.
    
    Args:
        y_true: True binary labels
        y_scores: Predicted scores/probabilities
        
    Returns:
        fpr, tpr, thresholds, auc_score
    """
    fpr, tpr, thresholds = roc_curve(y_true, y_scores)
    auc_score = auc(fpr, tpr)
    return fpr, tpr, thresholds, auc_score


def find_optimal_threshold(fpr, tpr, thresholds):
    """
    Find optimal threshold using Youden's J statistic.
    
    Args:
        fpr: False positive rates
        tpr: True positive rates
        thresholds: Threshold values
        
    Returns:
        Optimal threshold value
    """
    # Youden's J = TPR - FPR
    j_scores = tpr - fpr
    optimal_idx = np.argmax(j_scores)
    optimal_threshold = thresholds[optimal_idx]
    return optimal_threshold


def plot_roc_curve(fpr, tpr, auc_score, output_path: str, 
                   optimal_threshold: float = None):
    """
    Plot and save ROC curve.
    
    Args:
        fpr: False positive rates
        tpr: True positive rates
        auc_score: AUC score
        output_path: Path to save plot
        optimal_threshold: Optimal threshold value (optional)
    """
    plt.figure(figsize=(8, 6))
    plt.plot(fpr, tpr, color='darkorange', lw=2, 
             label=f'ROC curve (AUC = {auc_score:.3f})')
    plt.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--', 
             label='Random Classifier (AUC = 0.500)')
    
    plt.xlim([0.0, 1.0])
    plt.ylim([0.0, 1.05])
    plt.xlabel('False Positive Rate', fontsize=12)
    plt.ylabel('True Positive Rate', fontsize=12)
    plt.title('ROC Curve - Ransomware Detection', fontsize=14, fontweight='bold')
    plt.legend(loc="lower right", fontsize=10)
    plt.grid(True, alpha=0.3)
    
    if optimal_threshold:
        plt.text(0.6, 0.2, f'Optimal Threshold: {optimal_threshold:.3f}',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5),
                fontsize=10)
    
    plt.tight_layout()
    
    # Save plot
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"[*] ROC curve saved to: {output_path}")
    
    plt.close()


def analyze_dataset(dataset_path: str, output_dir: str = "../reports"):
    """
    Perform complete ROC analysis on dataset.
    
    Args:
        dataset_path: Path to CSV dataset file
        output_dir: Directory to save outputs
    """
    print("=" * 60)
    print("ROC CURVE ANALYSIS")
    print("=" * 60)
    
    # Load dataset
    print(f"\n[*] Loading dataset: {dataset_path}")
    df = load_dataset(dataset_path)
    print(f"    Total samples: {len(df)}")
    print(f"    Normal (0): {sum(df['label'] == 0)}")
    print(f"    Attack (1): {sum(df['label'] == 1)}")
    
    # Extract labels and scores
    y_true = df['label'].values
    y_scores = df['risk_score'].values
    
    # Calculate ROC curve
    print("\n[*] Calculating ROC curve...")
    fpr, tpr, thresholds, auc_score = calculate_roc_curve(y_true, y_scores)
    
    print(f"    AUC Score: {auc_score:.4f}")
    
    # Find optimal threshold
    optimal_threshold = find_optimal_threshold(fpr, tpr, thresholds)
    print(f"    Optimal Threshold: {optimal_threshold:.4f}")
    
    # Calculate metrics at optimal threshold
    y_pred_optimal = (y_scores >= optimal_threshold).astype(int)
    tp = np.sum((y_true == 1) & (y_pred_optimal == 1))
    fp = np.sum((y_true == 0) & (y_pred_optimal == 1))
    tn = np.sum((y_true == 0) & (y_pred_optimal == 0))
    fn = np.sum((y_true == 1) & (y_pred_optimal == 0))
    
    accuracy = (tp + tn) / len(y_true)
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0
    f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
    
    print(f"\n[*] Performance at Optimal Threshold:")
    print(f"    Accuracy: {accuracy:.4f}")
    print(f"    Precision: {precision:.4f}")
    print(f"    Recall: {recall:.4f}")
    print(f"    F1-Score: {f1_score:.4f}")
    print(f"    True Positives: {tp}")
    print(f"    False Positives: {fp}")
    print(f"    True Negatives: {tn}")
    print(f"    False Negatives: {fn}")
    
    # Plot ROC curve
    output_path = Path(output_dir) / "roc_curve.png"
    print(f"\n[*] Generating ROC curve plot...")
    plot_roc_curve(fpr, tpr, auc_score, str(output_path), optimal_threshold)
    
    # Save metrics to file
    metrics_path = Path(output_dir) / "roc_metrics.txt"
    with open(metrics_path, 'w') as f:
        f.write("ROC Analysis Results\n")
        f.write("=" * 40 + "\n\n")
        f.write(f"AUC Score: {auc_score:.4f}\n")
        f.write(f"Optimal Threshold: {optimal_threshold:.4f}\n\n")
        f.write("Performance at Optimal Threshold:\n")
        f.write(f"  Accuracy: {accuracy:.4f}\n")
        f.write(f"  Precision: {precision:.4f}\n")
        f.write(f"  Recall: {recall:.4f}\n")
        f.write(f"  F1-Score: {f1_score:.4f}\n")
        f.write(f"  True Positives: {tp}\n")
        f.write(f"  False Positives: {fp}\n")
        f.write(f"  True Negatives: {tn}\n")
        f.write(f"  False Negatives: {fn}\n")
    
    print(f"[*] Metrics saved to: {metrics_path}")
    print("\n[*] Analysis complete!")


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description='ROC Curve Analysis')
    parser.add_argument('--dataset', type=str, default='../data/sample_dataset.csv',
                       help='Path to dataset CSV file')
    parser.add_argument('--output-dir', type=str, default='../reports',
                       help='Output directory for reports')
    
    args = parser.parse_args()
    
    analyze_dataset(args.dataset, args.output_dir)


if __name__ == '__main__':
    main()




