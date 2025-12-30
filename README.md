# Behavior-based Ransomware Detector

A behavior-based ransomware detection system that monitors file system activities, detects anomalous behavior patterns, and provides early warning alerts.

## Project Overview

This project implements a real-time ransomware detection agent that:
- Monitors file system events (create, modify, delete, rename) in real-time
- Extracts behavioral features using sliding time windows
- Computes ransomware risk scores based on behavioral patterns
- Triggers alerts when suspicious activity is detected
- Generates labeled datasets for evaluation
- Performs ROC curve analysis with AUC calculation

## Repository Structure

```
ransomware-detector/
 ├── agent/
 │   ├── detector_agent.py      # Main detection agent
 │   ├── feature_extractor.py   # Feature extraction module
 │   └── scoring.py             # Risk scoring module
 ├── simulator/
 │   ├── simulate_normal.py     # Normal behavior simulator
 │   ├── simulate_attack.py     # Attack behavior simulator
 │   └── generate_dataset.py    # Dataset generator
 ├── analysis/
 │   └── roc_analysis.py        # ROC curve analysis
 ├── data/
 │   └── sample_dataset.csv     # Generated dataset
 ├── reports/
 │   └── roc_curve.png          # ROC curve plot
 ├── README.md
 ├── requirements.txt
 └── LICENSE
```

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Steps

1. Clone or download this repository

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### 1. Running the Detection Agent

Monitor a directory in real-time:

```bash
cd agent
python detector_agent.py --path ./monitor_dir --window 5 --threshold 0.5 --log ../data/agent_log.csv
```

**Parameters:**
- `--path`: Directory to monitor (default: `./monitor_dir`)
- `--window`: Time window size in seconds (default: 5)
- `--threshold`: Alert threshold (0-1, default: 0.5)
- `--log`: Log file path (CSV or JSON, optional)

**Example Output:**
```
[*] Monitoring started: ./monitor_dir
[*] Window size: 5 seconds
[*] Alert threshold: 0.5
[!] ALERT #1 - Ransomware behavior detected!
    Risk Score: 0.723
    Timestamp: 2024-12-29T20:30:15
    Total Events: 45
    Events/sec: 9.00
    Rename Ratio: 35.56%
    Modify Ratio: 44.44%
```

### 2. Generating Test Dataset

#### Option A: Manual Simulation

**Normal Behavior:**
```bash
cd simulator
python simulate_normal.py --dir ../monitor_dir --duration 60 --rate 0.5
```

**Attack Behavior:**
```bash
cd simulator
python simulate_attack.py --dir ../monitor_dir --duration 30 --files-per-burst 50
```

#### Option B: Automated Dataset Generation

Generate a complete labeled dataset:

```bash
cd simulator
python generate_dataset.py --output ../data/sample_dataset.csv --normal-duration 60 --attack-duration 30
```

This will:
1. Run normal behavior simulation with agent logging
2. Run attack behavior simulation with agent logging
3. Combine and label the data (0=normal, 1=attack)
4. Save to CSV file

### 3. Running ROC Analysis

Analyze the generated dataset and generate ROC curve:

```bash
cd analysis
python roc_analysis.py --dataset ../data/sample_dataset.csv --output-dir ../reports
```

**Outputs:**
- `reports/roc_curve.png`: ROC curve visualization
- `reports/roc_metrics.txt`: Performance metrics

**Example Output:**
```
[*] Loading dataset: ../data/sample_dataset.csv
    Total samples: 120
    Normal (0): 60
    Attack (1): 60
[*] Calculating ROC curve...
    AUC Score: 0.9234
    Optimal Threshold: 0.456
[*] Performance at Optimal Threshold:
    Accuracy: 0.8833
    Precision: 0.8571
    Recall: 0.9000
    F1-Score: 0.8780
```

## Behavioral Features

The system extracts the following features per time window:

- **total_events**: Total number of file system events
- **unique_file_count**: Number of unique files affected
- **create_count**: Number of file creation events
- **modify_count**: Number of file modification events
- **delete_count**: Number of file deletion events
- **rename_count**: Number of file rename/move events
- **rename_ratio**: Ratio of rename events to total events
- **modify_ratio**: Ratio of modify events to total events
- **events_per_second**: Average event rate

## Risk Scoring

The risk score (0-1) is computed using weighted indicators:

- **High Event Rate** (30%): Rapid file operations
- **High Rename Ratio** (25%): Frequent file renaming
- **High Modify Ratio** (20%): Bulk file modifications
- **Bulk Operations** (15%): Large number of events
- **Unique File Ratio** (10%): Many unique files affected

## Expected Outputs

### Agent Log Format (CSV)

```csv
timestamp,total_events,unique_file_count,create_count,modify_count,delete_count,rename_count,rename_ratio,modify_ratio,events_per_second,risk_score
2024-12-29T20:30:10,5,3,2,2,0,1,0.2,0.4,1.0,0.15
2024-12-29T20:30:15,45,40,5,20,0,20,0.444,0.444,9.0,0.723
```

### Dataset Format (CSV)

Same as agent log, with additional `label` column:
- `label = 0`: Normal behavior
- `label = 1`: Attack behavior

## Safety Notice

⚠️ **IMPORTANT**: The attack simulator (`simulate_attack.py`) safely simulates ransomware behavior by:
- Only creating and modifying files in the specified directory
- Using harmless file operations (no actual encryption)
- Adding `.encrypted` extensions for demonstration only

**DO NOT** use this tool on production systems or important data directories without proper testing.

## Troubleshooting

### Agent not detecting events
- Ensure the monitor directory exists
- Check file permissions
- Verify watchdog is installed correctly

### Low AUC scores
- Increase simulation duration for more data
- Adjust risk scoring thresholds in `scoring.py`
- Check that attack simulation is generating sufficient events

### Import errors
- Verify all dependencies are installed: `pip install -r requirements.txt`
- Check Python version (3.8+)
- Ensure you're running from the correct directory

## License

MIT License - See LICENSE file for details.

## Academic Use

This project is designed for academic research and coursework. For the complete academic report, see the `reports/` directory or refer to the project documentation.

## Contact

For questions or issues, please refer to the project documentation or contact the course instructor.




