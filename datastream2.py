import sqlite3
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import matplotlib.pyplot as plt

# ---------- CREATE TABLE ----------
def create_table():
    conn = sqlite3.connect("employee.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS employee_data (
        id INTEGER PRIMARY KEY,
        name TEXT,
        salary INTEGER
    )
    """)

    conn.commit()
    conn.close()

# ---------- LOAD DATA FUNCTION ----------
def load_data(file_path):
    print("Reading file and updating database...")

    conn = sqlite3.connect("employee.db")
    cursor = conn.cursor()

    # ✅ BEFORE COUNT
    cursor.execute("SELECT COUNT(*) FROM employee_data")
    before_count = cursor.fetchone()[0]

    with open(file_path, "r") as f:
        lines = f.readlines()

    for line in lines:
        if line.strip() == "":
            continue

        id, name, salary = line.strip().split(",")

        cursor.execute("""
        INSERT OR IGNORE INTO employee_data (id, name, salary)
        VALUES (?, ?, ?)
        """, (int(id), name, int(salary)))

    conn.commit()

    # ✅ AFTER COUNT
    cursor.execute("SELECT COUNT(*) FROM employee_data")
    after_count = cursor.fetchone()[0]

    # ✅ Show data
    cursor.execute("SELECT * FROM employee_data")
    rows = cursor.fetchall()

    print("\n✅ Current Data in DB:")
    for row in rows:
        print(row)

    conn.close()

    # ✅ DRAW GRAPH
    plot_graph(before_count, after_count)


# ---------- GRAPH FUNCTION ----------
def plot_graph(before, after):
    labels = ['Before Update', 'After Update']
    values = [before, after]

    plt.figure()
    plt.bar(labels, values)
    plt.title("Database Record Count Comparison")
    plt.xlabel("State")
    plt.ylabel("Number of Records")

    plt.savefig("output_graph.png")  # saves graph as image
    plt.show()


# ---------- FILE WATCHER ----------
class FileHandler(FileSystemEventHandler):
    def on_modified(self, event):
        if event.src_path.endswith("data.txt"):
            print("\n📂 File change detected!")
            load_data("data.txt")


# ---------- MAIN PROGRAM ----------
if __name__ == "__main__":

    create_table()

    load_data("data.txt")

    event_handler = FileHandler()
    observer = Observer()
    observer.schedule(event_handler, path=".", recursive=False)
    observer.start()

    print("\n👀 Watching for file changes... Press Ctrl+C to stop.\n")

    try:
        while True:
            time.sleep(5)
    except KeyboardInterrupt:
        observer.stop()

    observer.join()