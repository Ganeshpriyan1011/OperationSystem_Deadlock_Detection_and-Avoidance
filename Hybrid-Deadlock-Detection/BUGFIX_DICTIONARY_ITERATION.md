# Bug Fix: Dictionary Changed Size During Iteration

## Error Message
```
RuntimeError: dictionary changed size during iteration
```

## Root Cause

The error occurred in the `detect_cycle_from_df()` function at line 61:

```python
for tid in dependency_graph:  # ❌ PROBLEMATIC
    if dfs(tid):
        return True, involved_transactions
```

### Why This Happened

1. `dependency_graph` is a `defaultdict(list)`
2. When iterating over it with `for tid in dependency_graph:`
3. The `dfs()` function accesses `dependency_graph[tid]` for various transaction IDs
4. If a transaction ID doesn't exist in the dictionary, `defaultdict` **automatically creates a new entry**
5. This modifies the dictionary **while we're iterating over it**
6. Python raises `RuntimeError: dictionary changed size during iteration`

### Example Scenario

```python
dependency_graph = defaultdict(list)
dependency_graph['T1'] = ['T2']
dependency_graph['T2'] = ['T3']

# During iteration:
for tid in dependency_graph:  # Iterating over ['T1', 'T2']
    # Inside dfs(), we might access dependency_graph['T3']
    # defaultdict creates dependency_graph['T3'] = []
    # Now dictionary has ['T1', 'T2', 'T3'] - SIZE CHANGED!
    # Python throws RuntimeError
```

## Solution

Convert the dictionary keys to a **list** before iterating:

```python
# Convert to list to avoid "dictionary changed size during iteration" error
for tid in list(dependency_graph.keys()):  # ✅ FIXED
    if dfs(tid):
        return True, involved_transactions
```

### Why This Works

1. `list(dependency_graph.keys())` creates a **snapshot** of the keys at that moment
2. We iterate over the **list copy**, not the dictionary itself
3. Even if `defaultdict` adds new entries during iteration, it doesn't affect our list
4. No more `RuntimeError`!

## Code Changes

**File**: `app.py`  
**Function**: `detect_cycle_from_df()`  
**Line**: 62

### Before (Broken)
```python
for tid in dependency_graph:
    if dfs(tid):
        return True, involved_transactions
```

### After (Fixed)
```python
# Convert to list to avoid "dictionary changed size during iteration" error
for tid in list(dependency_graph.keys()):
    if dfs(tid):
        return True, involved_transactions
```

## Testing

After this fix, the application should work correctly with both:

1. ✅ `transactions.csv` (with deadlocks)
2. ✅ `transactions_no_deadlock.csv` (without deadlocks)

No more dictionary iteration errors!

## Related Python Concepts

### When This Error Occurs

This error happens when you:
- Iterate over a dictionary: `for key in dict:`
- Modify the dictionary during iteration (add/remove keys)

### Common Solutions

1. **Convert to list** (our solution):
   ```python
   for key in list(dict.keys()):
   ```

2. **Use dict.copy()**:
   ```python
   for key in dict.copy():
   ```

3. **Collect keys first**:
   ```python
   keys = list(dict.keys())
   for key in keys:
   ```

### Best Practice

When using `defaultdict` in algorithms that might access non-existent keys during iteration:
- Always convert to list before iterating
- Or ensure all keys exist before starting iteration
- Or use regular `dict` with `.get()` method instead

## Status

✅ **FIXED** - Server is running correctly at http://127.0.0.1:5000
