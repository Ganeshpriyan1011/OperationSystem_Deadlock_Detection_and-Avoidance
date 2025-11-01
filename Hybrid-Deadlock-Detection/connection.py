from cassandra.cluster import Cluster

try:
    # Connect to the Cassandra database
    cluster = Cluster(['127.0.0.1'])  # or ['localhost']
    session = cluster.connect()
    print("Connection established successfully!")

    # Create and use the keyspace
    session.execute("""
        CREATE KEYSPACE IF NOT EXISTS test
        WITH replication = {'class': 'SimpleStrategy', 'replication_factor': 1}
    """)

    session.set_keyspace('test')
    print("Keyspace 'test' is now active.")

except Exception as e:
    print("An error occurred:", e)
