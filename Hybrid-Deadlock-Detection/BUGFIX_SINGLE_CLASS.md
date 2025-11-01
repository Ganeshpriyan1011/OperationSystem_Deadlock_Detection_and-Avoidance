# Bug Fix: Single Class ML Training Error

## Error Message
```
ValueError: y contains 1 class after sample_weight trimmed classes with zero weights, 
while a minimum of 2 classes are required.
```

## Root Cause

Machine Learning classification models require **at least 2 classes** to train:
- Class 0: No deadlock
- Class 1: Deadlock

When using `transactions_no_deadlock.csv`, all values in the `deadlock_occurred` column are **0** (no deadlocks). This means there's only **1 class**, which causes the ML models to fail.

### Why This Happens

```python
# In transactions_no_deadlock.csv:
deadlock_occurred: [0, 0, 0, 0, 0, ...]  # Only class 0

# ML models need:
deadlock_occurred: [0, 0, 1, 0, 1, ...]  # Both class 0 AND class 1
```

## Solution

Added **class diversity check** before ML training in both `analyze_ml()` and `analyze_hybrid()` functions:

### Code Changes

#### 1. ML Method (`analyze_ml`)

**Before (Broken):**
```python
def analyze_ml(df):
    X = df[["lock_held", "lock_requested"]]
    y = df["deadlock_occurred"]
    X_train, X_test, y_train, y_test = train_test_split(X, y, ...)
    model = RandomForestClassifier(...)
    model.fit(X_train, y_train)  # ❌ FAILS if only 1 class
```

**After (Fixed):**
```python
def analyze_ml(df):
    X = df[["lock_held", "lock_requested"]]
    y = df["deadlock_occurred"]
    
    # ✅ Check if we have at least 2 classes
    unique_classes = y.nunique()
    is_deadlock, involved = detect_cycle_from_df(df)
    graph_data = build_wait_for_graph(df)
    
    if unique_classes < 2:
        # Skip ML training, use graph-based detection only
        return {
            "method": "ml",
            "deadlock": bool(is_deadlock),
            "involved_transactions": involved,
            "metrics": None,
            "message": f"ML training skipped: Only {unique_classes} class found..."
        }
    
    # Continue with ML training if we have 2+ classes
    X_train, X_test, y_train, y_test = train_test_split(X, y, ...)
    model.fit(X_train, y_train)
```

#### 2. Hybrid Method (`analyze_hybrid`)

Same fix applied to the hybrid method, which uses `GradientBoostingClassifier`.

### Additional Improvements

1. **Added `zero_division=0`** parameter to `classification_report()` to handle edge cases
2. **Graph-based detection still works** even when ML training is skipped
3. **Clear user message** explaining why ML was skipped

## Test Files Created

### 1. `transactions_no_deadlock.csv`
- **30 transactions**
- **All deadlock_occurred = 0** (single class)
- **Use case**: Test system with no deadlocks
- **Expected**: ML skipped, graph-based detection works

### 2. `transactions_mixed.csv` (NEW)
- **30 transactions**
- **Mix of 0s and 1s** (both classes)
- **7 deadlocks** (class 1)
- **23 normal** (class 0)
- **Use case**: Test full ML + graph detection
- **Expected**: Both ML and graph work perfectly

### 3. `transactions.csv` (Original)
- **50+ transactions**
- **Multiple deadlocks**
- **Use case**: Full testing with complex scenarios

## How It Works Now

### Scenario 1: No Deadlocks (Single Class)
```
Upload: transactions_no_deadlock.csv
Method: Hybrid
Result: 
  ✅ Graph-based detection: "No deadlock detected"
  ⚠️ ML training skipped (only 1 class)
  ✅ Wait-for graph shows clean system
  ✅ Avoidance techniques: "No conflicts detected"
```

### Scenario 2: Mixed (Both Classes)
```
Upload: transactions_mixed.csv
Method: Hybrid
Result:
  ✅ Graph-based detection: "Deadlock detected"
  ✅ ML training successful
  ✅ ML metrics displayed
  ✅ Wait-for graph shows conflicts
  ✅ Avoidance techniques show recommendations
```

### Scenario 3: Complex (Original)
```
Upload: transactions.csv
Method: Hybrid
Result:
  ✅ Full analysis with ML + graph
  ✅ All features working
```

## User Experience

### Before Fix
```
User uploads transactions_no_deadlock.csv
Clicks "Analyze" with Hybrid method
❌ ERROR: "y contains 1 class after sample_weight trimmed..."
🔴 Application crashes
```

### After Fix
```
User uploads transactions_no_deadlock.csv
Clicks "Analyze" with Hybrid method
✅ SUCCESS: "Hybrid analysis (Graph-based only): No deadlock detected. 
            ML training skipped: only 1 class found."
🟢 Application works perfectly
📊 Graph shows clean system
```

## Technical Details

### Class Diversity Check
```python
unique_classes = y.nunique()  # Count unique values in deadlock_occurred

if unique_classes < 2:
    # Only 0s or only 1s → Skip ML
    # Use graph-based detection instead
else:
    # Both 0s and 1s → Train ML model
```

### Graceful Degradation
When ML can't train:
1. ✅ Graph-based detection still works
2. ✅ Wait-for graph still displays
3. ✅ Avoidance techniques still run
4. ✅ User gets clear explanation
5. ✅ No errors or crashes

## Testing Checklist

Test all three CSV files with all methods:

| File | Method | Expected Result |
|------|--------|----------------|
| transactions_no_deadlock.csv | Cycle | ✅ No deadlock |
| transactions_no_deadlock.csv | ML | ✅ ML skipped, graph works |
| transactions_no_deadlock.csv | Hybrid | ✅ ML skipped, graph works |
| transactions_mixed.csv | Cycle | ✅ Deadlock detected |
| transactions_mixed.csv | ML | ✅ Full ML + graph |
| transactions_mixed.csv | Hybrid | ✅ Full ML + graph |
| transactions.csv | Any | ✅ Full analysis |

## Summary

**Problem**: ML models require at least 2 classes, but some datasets only have 1 class

**Solution**: 
1. Check class diversity before ML training
2. Skip ML if only 1 class found
3. Fall back to graph-based detection
4. Inform user clearly

**Result**: Application now handles **all types of datasets** gracefully! 🎉

## Files Modified

- `app.py` - Added class diversity checks in `analyze_ml()` and `analyze_hybrid()`

## Files Created

- `transactions_no_deadlock.csv` - Test file with no deadlocks (single class)
- `transactions_mixed.csv` - Test file with both classes
- `BUGFIX_SINGLE_CLASS.md` - This documentation
