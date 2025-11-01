from cassandra.cluster import Cluster
from collections import defaultdict
import uuid
from datetime import datetime, timedelta
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

cluster = Cluster(['127.0.0.1']) 
session = cluster.connect('test')  

session.execute("""
    CREATE TABLE IF NOT EXISTS deadlock_info (
        deadlock_id UUID PRIMARY KEY,
        timestamp TIMESTAMP,
        involved_transactions LIST<UUID>,
        status TEXT
    )
""")

df = pd.read_csv('transactions.csv')

df['timestamp'] = pd.to_datetime(df['timestamp'], format='%Y-%m-%d %H:%M:%S')

df['time_interval'] = df['timestamp'].diff().dt.total_seconds().fillna(0)

X = df[['lock_held', 'lock_requested', 'time_interval']]
y = df['deadlock_occurred']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

model = GradientBoostingClassifier(n_estimators=100, learning_rate=0.1, random_state=42)
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
print(classification_report(y_test, y_pred))

dependency_graph = defaultdict(list)

for i, transaction_id in enumerate(df['transaction_id']):
    if df['lock_requested'][i]:
        for j, holder_transaction_id in enumerate(df['transaction_id']):
            if df['lock_held'][j] and i != j:
                dependency_graph[transaction_id].append(holder_transaction_id)

def detect_cycle(graph):
    visited = set()
    stack = set()
    involved_transactions = []

    def dfs(transaction_id):
        if transaction_id in stack: 
            return True
        if transaction_id in visited:
            return False

        visited.add(transaction_id)
        stack.add(transaction_id)
        involved_transactions.append(transaction_id)

        for dependent_id in graph[transaction_id]:
            if dfs(dependent_id):
                return True

        stack.remove(transaction_id)
        return False

    for transaction_id in graph:
        if dfs(transaction_id):
            return True, involved_transactions
    return False, []

is_deadlock, involved_transactions = detect_cycle(dependency_graph)

last_transaction = df.iloc[-1]
current_features = [[last_transaction['lock_held'], 
                     last_transaction['lock_requested'], 
                     last_transaction['time_interval']]]

predicted_deadlock = model.predict(current_features)

recent_deadlock_threshold = 10
recent_deadlock = (
    df[df['deadlock_occurred'] == 1]['time_interval'].max() >= recent_deadlock_threshold
)

if is_deadlock or predicted_deadlock[0] == 1 or recent_deadlock:
    print("\nDeadlock detected!")
    
    involved_transactions_uuid = [uuid.UUID(tid) for tid in involved_transactions]

    deadlock_id = uuid.uuid4()
    timestamp = datetime.now()

    session.execute("""
        INSERT INTO deadlock_info (deadlock_id, timestamp, involved_transactions, status)
        VALUES (%s, %s, %s, %s)
    """, (deadlock_id, timestamp, involved_transactions_uuid, 'active'))

    print(f"Deadlock information stored with ID {deadlock_id}")
else:
    print("No deadlock detected.")

print("\nFinal state of transactions:")
print(f"Transaction {last_transaction['transaction_id']}: State = COMPLETED, Resource = {last_transaction['lock_held']}")
