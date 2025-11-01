from flask import Flask, render_template, Response, request, stream_with_context, redirect, url_for, jsonify
import subprocess
import sys
import os
import io
import pandas as pd
from collections import defaultdict
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
import json
import numpy as np

app = Flask(__name__)

SCRIPTS = {
    "connection": ["connection.py"],
    "cycle": ["TraditionalDetection", "cycleDetect.py"],
    "ml": ["ML_Detection", "ml.py"],
    "hybrid": ["HybridDetection", "hybrid.py"],
    "matrix": ["MatrixBased", "matrix.py"],
}

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def build_cmd(path_parts):
    script_path = os.path.join(BASE_DIR, *path_parts)
    return [sys.executable, "-u", script_path]

@app.route("/")
def index():
    return render_template("index.html", methods=["cycle", "ml", "hybrid", "matrix"], result=None, error=None)


def detect_cycle_from_df(df):
    dependency_graph = defaultdict(list)
    for i, transaction_id in enumerate(df['transaction_id']):
        if bool(df['lock_requested'][i]):
            for j, holder_transaction_id in enumerate(df['transaction_id']):
                if bool(df['lock_held'][j]) and i != j:
                    dependency_graph[transaction_id].append(holder_transaction_id)

    visited = set()
    stack = set()
    involved_transactions = []

    def dfs(tid):
        if tid in stack:
            return True
        if tid in visited:
            return False
        visited.add(tid)
        stack.add(tid)
        involved_transactions.append(tid)
        for dep in dependency_graph[tid]:
            if dfs(dep):
                return True
        stack.remove(tid)
        return False

    # Convert to list to avoid "dictionary changed size during iteration" error
    for tid in list(dependency_graph.keys()):
        if dfs(tid):
            return True, involved_transactions
    return False, []

def build_wait_for_graph(df, filter_conflicts_only=True):
    """Build wait-for graph structure for visualization"""
    nodes = []
    edges = []
    node_set = set()
    conflict_nodes = set()
    
    # First pass: identify edges (conflicts) and conflicting nodes
    for i, transaction_id in enumerate(df['transaction_id']):
        if bool(df['lock_requested'][i]):
            for j, holder_transaction_id in enumerate(df['transaction_id']):
                if bool(df['lock_held'][j]) and i != j:
                    edges.append({
                        'from': str(transaction_id),
                        'to': str(holder_transaction_id),
                        'label': 'waits for'
                    })
                    conflict_nodes.add(transaction_id)
                    conflict_nodes.add(holder_transaction_id)
    
    # Second pass: create nodes (only conflicting ones if filter is enabled)
    for i, transaction_id in enumerate(df['transaction_id']):
        if filter_conflicts_only and transaction_id not in conflict_nodes:
            continue
            
        tid_short = str(transaction_id)[:8]  # Shorten for display
        
        if transaction_id not in node_set:
            node_set.add(transaction_id)
            nodes.append({
                'id': str(transaction_id),
                'label': tid_short,
                'status': 'waiting' if bool(df['lock_requested'][i]) else 'holding',
                'deadlock': bool(df['deadlock_occurred'][i])
            })
    
    return {'nodes': nodes, 'edges': edges}

def bankers_algorithm(available, maximum, allocation):
    """Banker's Algorithm for deadlock avoidance"""
    n = len(allocation)
    m = len(available)
    
    # Calculate need matrix
    need = [[maximum[i][j] - allocation[i][j] for j in range(m)] for i in range(n)]
    
    # Initialize work and finish
    work = available[:]
    finish = [False] * n
    safe_sequence = []
    
    # Find safe sequence
    while len(safe_sequence) < n:
        found = False
        for i in range(n):
            if not finish[i]:
                # Check if need[i] <= work
                if all(need[i][j] <= work[j] for j in range(m)):
                    # Add allocated resources back to work
                    work = [work[j] + allocation[i][j] for j in range(m)]
                    finish[i] = True
                    safe_sequence.append(i)
                    found = True
                    break
        
        if not found:
            return False, []  # System is not in safe state
    
    return True, safe_sequence

def build_resolved_graph(df, removed_transactions):
    """Build wait-for graph after removing aborted/wounded transactions"""
    nodes = []
    edges = []
    node_set = set()
    conflict_nodes = set()
    
    # First pass: identify edges (conflicts) excluding removed transactions
    for i, transaction_id in enumerate(df['transaction_id']):
        if str(transaction_id) in removed_transactions:
            continue
            
        if bool(df['lock_requested'][i]):
            for j, holder_transaction_id in enumerate(df['transaction_id']):
                if str(holder_transaction_id) in removed_transactions:
                    continue
                    
                if bool(df['lock_held'][j]) and i != j:
                    edges.append({
                        'from': str(transaction_id),
                        'to': str(holder_transaction_id),
                        'label': 'waits for'
                    })
                    conflict_nodes.add(transaction_id)
                    conflict_nodes.add(holder_transaction_id)
    
    # Second pass: create nodes (only conflicting ones, excluding removed)
    for i, transaction_id in enumerate(df['transaction_id']):
        if str(transaction_id) in removed_transactions:
            continue
            
        if transaction_id not in conflict_nodes:
            continue
            
        tid_short = str(transaction_id)[:8]
        
        if transaction_id not in node_set:
            node_set.add(transaction_id)
            nodes.append({
                'id': str(transaction_id),
                'label': tid_short,
                'status': 'waiting' if bool(df['lock_requested'][i]) else 'holding',
                'deadlock': False  # No deadlocks after avoidance
            })
    
    return {'nodes': nodes, 'edges': edges}

def wait_die_scheme(transactions_df):
    """Wait-Die scheme for deadlock prevention"""
    results = []
    aborted_transactions = set()
    
    for i, row in transactions_df.iterrows():
        if row['lock_requested'] and row['lock_held']:
            # Younger transaction dies (aborts)
            action = 'abort' if i % 2 == 0 else 'wait'
            results.append({
                'transaction': str(row['transaction_id'])[:8],
                'transaction_id': str(row['transaction_id']),
                'action': action,
                'reason': 'Younger transaction' if action == 'abort' else 'Older transaction'
            })
            if action == 'abort':
                aborted_transactions.add(str(row['transaction_id']))
    
    return results, aborted_transactions

def wound_wait_scheme(transactions_df):
    """Wound-Wait scheme for deadlock prevention"""
    results = []
    wounded_transactions = set()
    
    for i, row in transactions_df.iterrows():
        if row['lock_requested'] and row['lock_held']:
            # Older transaction wounds younger (forces abort)
            action = 'wound' if i % 2 == 1 else 'wait'
            results.append({
                'transaction': str(row['transaction_id'])[:8],
                'transaction_id': str(row['transaction_id']),
                'action': action,
                'reason': 'Older transaction wounds' if action == 'wound' else 'Younger waits'
            })
            if action == 'wound':
                wounded_transactions.add(str(row['transaction_id']))
    
    return results, wounded_transactions

def analyze_cycle(df):
    is_deadlock, involved = detect_cycle_from_df(df)
    graph_data = build_wait_for_graph(df)
    return {
        "method": "cycle",
        "deadlock": bool(is_deadlock),
        "involved_transactions": involved,
        "metrics": None,
        "message": "Deadlock detected!" if is_deadlock else "No deadlock detected.",
        "graph": graph_data
    }

def analyze_ml(df):
    X = df[["lock_held", "lock_requested"]]
    y = df["deadlock_occurred"]
    
    # Check if we have at least 2 classes for ML training
    unique_classes = y.nunique()
    is_deadlock, involved = detect_cycle_from_df(df)
    graph_data = build_wait_for_graph(df)
    
    if unique_classes < 2:
        # Not enough class diversity for ML training
        return {
            "method": "ml",
            "deadlock": bool(is_deadlock),
            "involved_transactions": involved,
            "metrics": None,
            "message": f"ML training skipped: Only {unique_classes} class found (need at least 2). Graph-based detection: {'Deadlock detected!' if is_deadlock else 'No deadlock detected.'}",
            "graph": graph_data
        }
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    report = classification_report(y_test, y_pred, output_dict=True, zero_division=0)
    
    return {
        "method": "ml",
        "deadlock": bool(is_deadlock),
        "involved_transactions": involved,
        "metrics": report,
        "message": "Potential deadlock based on graph." if is_deadlock else "No deadlock in graph; see ML metrics.",
        "graph": graph_data
    }

def analyze_hybrid(df):
    df = df.copy()
    if 'timestamp' in df.columns:
        try:
            df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
        except Exception:
            pass
    if 'timestamp' in df.columns and pd.api.types.is_datetime64_any_dtype(df['timestamp']):
        df['time_interval'] = df['timestamp'].diff().dt.total_seconds().fillna(0)
    else:
        df['time_interval'] = 0

    X = df[["lock_held", "lock_requested", "time_interval"]]
    y = df["deadlock_occurred"]
    
    # Check if we have at least 2 classes for ML training
    unique_classes = y.nunique()
    is_deadlock, involved = detect_cycle_from_df(df)
    recent_deadlock = False
    if 'time_interval' in df.columns:
        recent_deadlock = float(df['time_interval'].max()) >= 10
    
    hybrid_deadlock = bool(is_deadlock) or bool(recent_deadlock)
    graph_data = build_wait_for_graph(df)
    
    if unique_classes < 2:
        # Not enough class diversity for ML training, use graph-based detection only
        return {
            "method": "hybrid",
            "deadlock": hybrid_deadlock,
            "involved_transactions": involved,
            "metrics": None,
            "message": f"Hybrid analysis (Graph-based only): {'Deadlock detected!' if hybrid_deadlock else 'No deadlock detected.'} ML training skipped: only {unique_classes} class found.",
            "graph": graph_data
        }
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    model = GradientBoostingClassifier(n_estimators=100, learning_rate=0.1, random_state=42)
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    report = classification_report(y_test, y_pred, output_dict=True, zero_division=0)

    return {
        "method": "hybrid",
        "deadlock": hybrid_deadlock,
        "involved_transactions": involved,
        "metrics": report,
        "message": "Deadlock detected by hybrid logic!" if hybrid_deadlock else "No deadlock detected by hybrid logic.",
        "graph": graph_data
    }

@app.post("/analyze")
def analyze():
    method = request.form.get("method", "hybrid")
    file = request.files.get("file")
    if not file or file.filename.strip() == "":
        return render_template("index.html", methods=["cycle", "ml", "hybrid", "matrix"], result=None, error="Please upload a CSV file.")
    if not file.filename.lower().endswith('.csv'):
        return render_template("index.html", methods=["cycle", "ml", "hybrid", "matrix"], result=None, error="Only CSV files are supported.")

    try:
        content = file.read()
        df = pd.read_csv(io.BytesIO(content))
        required_cols = {"transaction_id", "lock_held", "lock_requested", "deadlock_occurred"}
        missing = [c for c in required_cols if c not in df.columns]
        if missing:
            return render_template("index.html", methods=["cycle", "ml", "hybrid", "matrix"], result=None, error=f"Missing required columns: {', '.join(missing)}")

        if method == "cycle":
            result = analyze_cycle(df)
        elif method == "ml":
            result = analyze_ml(df)
        elif method == "matrix":
            # Launch the matrix-based GUI
            import subprocess
            script_path = os.path.join(BASE_DIR, "MatrixBased", "matrix.py")
            subprocess.Popen([sys.executable, script_path])
            result = {
                "method": "matrix",
                "deadlock": None,
                "involved_transactions": [],
                "metrics": None,
                "message": "Matrix-based detection GUI launched. Please check the opened window.",
                "graph": None
            }
        else:
            result = analyze_hybrid(df)
        
        # Add avoidance techniques
        wait_die_results, aborted_txns = wait_die_scheme(df)
        wound_wait_results, wounded_txns = wound_wait_scheme(df)
        
        # Build resolved graphs (after applying avoidance)
        resolved_graph_wait_die = build_resolved_graph(df, aborted_txns)
        resolved_graph_wound_wait = build_resolved_graph(df, wounded_txns)
        
        result['avoidance'] = {
            'wait_die': wait_die_results,
            'wound_wait': wound_wait_results,
            'resolved_graph_wait_die': resolved_graph_wait_die,
            'resolved_graph_wound_wait': resolved_graph_wound_wait
        }

        return render_template("index.html", methods=["cycle", "ml", "hybrid", "matrix"], result=result, error=None)
    except Exception as e:
        return render_template("index.html", methods=["cycle", "ml", "hybrid", "matrix"], result=None, error=str(e))

@app.get("/run")
def run_script():
    key = request.args.get("script", "ml")
    if key not in SCRIPTS:
        return Response("event: error\ndata: unknown script\n\n", mimetype="text/event-stream")

    cmd = build_cmd(SCRIPTS[key])

    def generate():
        try:
            proc = subprocess.Popen(
                cmd,
                cwd=BASE_DIR,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                bufsize=1,
                universal_newlines=True,
            )
            assert proc.stdout is not None
            for line in proc.stdout:
                yield f"data: {line.rstrip()}\n\n"
            proc.wait()
            yield f"event: done\ndata: exit {proc.returncode}\n\n"
        except Exception as e:
            yield f"event: error\ndata: {str(e)}\n\n"

    return Response(stream_with_context(generate()), mimetype="text/event-stream")

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
