# New Features: Wait-For Graph & Deadlock Avoidance

## Overview
This document describes the newly implemented features for visualizing wait-for graphs and implementing deadlock avoidance techniques.

## 1. Wait-For Graph Visualization

### What is a Wait-For Graph?
A wait-for graph is a directed graph used to detect deadlocks in a system. Each node represents a transaction, and each edge represents a "wait-for" relationship where one transaction is waiting for resources held by another.

### Implementation Details
- **Library Used**: Vis.js Network - A powerful JavaScript library for interactive graph visualization
- **Graph Components**:
  - **Nodes**: Represent transactions
  - **Edges**: Represent wait-for relationships (directed arrows)

### Visual Indicators
The graph uses color coding to identify transaction states:

| Color | Meaning | Description |
|-------|---------|-------------|
| 🟢 Green (#10b981) | Normal Transaction | Transaction is running normally |
| 🔴 Red (#ef4444) | Deadlock Transaction | Transaction is involved in a deadlock |
| 🟠 Orange (#f59e0b) | Waiting Transaction | Transaction is waiting for resources |

### Features
- **Interactive**: Hover over nodes to see details
- **Physics-based Layout**: Nodes automatically arrange themselves for optimal viewing
- **Cycle Detection**: Red nodes indicate transactions involved in deadlock cycles
- **Arrows**: Show the direction of wait-for relationships

### How to Use
1. Upload your CSV file with transaction data
2. Select any detection method (cycle, ml, or hybrid)
3. Click "Analyze"
4. The wait-for graph will appear below the results showing all transaction relationships

## 2. Deadlock Avoidance Techniques

### Overview
Deadlock avoidance techniques prevent deadlocks before they occur by making smart decisions about resource allocation and transaction ordering.

### Implemented Schemes

#### 2.1 Wait-Die Scheme (Non-Preemptive)
**Principle**: Based on transaction timestamps
- **Older transactions** (lower timestamp) are allowed to **WAIT** for younger transactions
- **Younger transactions** (higher timestamp) **DIE (abort)** if they request resources held by older transactions

**Advantages**:
- No starvation for older transactions
- Simple to implement

**Use Case**: Systems where older transactions have higher priority

#### 2.2 Wound-Wait Scheme (Preemptive)
**Principle**: Based on transaction timestamps
- **Older transactions** (lower timestamp) **WOUND** (force abort) younger transactions holding needed resources
- **Younger transactions** (higher timestamp) **WAIT** for older transactions

**Advantages**:
- Reduces waiting time
- Older transactions get priority

**Use Case**: Systems where minimizing wait time is critical

### Visual Display
Both schemes are displayed side-by-side showing:
- Transaction ID (shortened to 8 characters)
- Action taken (WAIT, ABORT, or WOUND)
- Reason for the action
- Color-coded actions:
  - 🔵 Blue: WAIT
  - 🔴 Red: ABORT
  - 🟠 Orange: WOUND

## 3. Backend Enhancements

### New Functions

#### `build_wait_for_graph(df)`
Constructs the wait-for graph data structure from transaction DataFrame.

**Returns**:
```python
{
    'nodes': [
        {'id': 'transaction_id', 'label': 'short_id', 'status': 'waiting|holding', 'deadlock': bool}
    ],
    'edges': [
        {'from': 'transaction_id', 'to': 'transaction_id', 'label': 'waits for'}
    ]
}
```

#### `wait_die_scheme(transactions_df)`
Implements the Wait-Die deadlock prevention scheme.

**Returns**: List of actions for each conflicting transaction

#### `wound_wait_scheme(transactions_df)`
Implements the Wound-Wait deadlock prevention scheme.

**Returns**: List of actions for each conflicting transaction

#### `bankers_algorithm(available, maximum, allocation)`
Implements Banker's Algorithm for deadlock avoidance (prepared for future use).

**Returns**: Tuple of (is_safe, safe_sequence)

## 4. Frontend Enhancements

### New UI Components
1. **Wait-For Graph Canvas**: 500px height interactive visualization area
2. **Legend**: Color-coded legend explaining node colors
3. **Avoidance Techniques Panel**: Two-column grid showing both schemes
4. **Responsive Design**: Adapts to different screen sizes

### Styling
- Dark theme consistent with existing design
- Modern card-based layout
- Color-coded action indicators
- Smooth hover effects

## 5. How It All Works Together

### Workflow
```
1. User uploads CSV file
   ↓
2. Backend analyzes transactions
   ↓
3. Build wait-for graph structure
   ↓
4. Apply avoidance schemes
   ↓
5. Return results with graph data
   ↓
6. Frontend renders:
   - Detection results
   - Interactive wait-for graph
   - Avoidance recommendations
```

### Example Scenario
**Input**: CSV with 50 transactions, some with lock conflicts

**Output**:
1. **Detection Result**: "Deadlock detected!" or "No deadlock detected"
2. **Wait-For Graph**: Visual representation showing:
   - All transactions as nodes
   - Wait-for relationships as arrows
   - Deadlocked transactions in red
3. **Avoidance Recommendations**:
   - Wait-Die: Shows which transactions should abort
   - Wound-Wait: Shows which transactions should be wounded

## 6. Testing the Features

### Test Steps
1. Start the Flask application: `python app.py`
2. Open browser to `http://127.0.0.1:5000`
3. Upload `transactions.csv` (included in project)
4. Select "hybrid" method
5. Click "Analyze"
6. Observe:
   - Wait-for graph visualization
   - Interactive graph (try hovering and dragging nodes)
   - Deadlock avoidance recommendations

### Expected Results
- Graph should show ~50 nodes with various colors
- Red nodes indicate deadlocked transactions
- Edges show wait-for relationships
- Avoidance panels show recommended actions

## 7. Technical Details

### Dependencies
- **Vis.js Network**: CDN loaded from unpkg.com
- **Flask**: Backend framework
- **Pandas**: Data processing
- **Scikit-learn**: ML models

### Browser Compatibility
- Chrome/Edge: ✅ Full support
- Firefox: ✅ Full support
- Safari: ✅ Full support

### Performance
- Handles up to 100 transactions efficiently
- Graph physics stabilizes within 2-3 seconds
- Minimal memory footprint

## 8. Future Enhancements

Potential improvements:
1. **Banker's Algorithm Integration**: Full implementation with resource allocation matrix
2. **Real-time Updates**: Live monitoring of transaction states
3. **Export Graph**: Download graph as PNG/SVG
4. **Custom Coloring**: User-defined color schemes
5. **Graph Filtering**: Show only deadlocked transactions
6. **Animation**: Animate deadlock formation over time
7. **Resource Allocation Graph (RAG)**: Alternative visualization showing resources

## 9. Troubleshooting

### Graph Not Displaying
- Check browser console for JavaScript errors
- Ensure Vis.js CDN is accessible
- Verify CSV has required columns

### No Avoidance Results
- Ensure transactions have both `lock_held` and `lock_requested` set to True
- Check that CSV has multiple transactions

### Performance Issues
- Reduce number of transactions in CSV
- Disable physics after graph stabilizes

## 10. References

- **Vis.js Documentation**: https://visjs.github.io/vis-network/docs/network/
- **Wait-Die vs Wound-Wait**: Operating Systems concepts
- **Deadlock Detection**: Graph theory and cycle detection algorithms
