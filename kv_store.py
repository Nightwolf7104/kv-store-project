"""Simple persistent key-value store using append-only storage.

Supported commands:
- SET <key> <value>
- GET <key>
- EXIT

Data is persisted in an append-only file named data.db.
The in-memory index is implemented using a list, not a dict/map.
"""

import os

DB_FILE = "data.db"


class KVStore:
    """A simple persistent key-value store with a custom list-based index."""

    def __init__(self):
        """Initialize the store and rebuild state from disk."""
        self.entries = []
        self.load_from_disk()

    def find_key_index(self, key):
        """Return the index of a key in the in-memory list, or -1 if not found."""
        for i in range(len(self.entries)):
            if self.entries[i][0] == key:
                return i
        return -1

    def upsert_entry(self, key, value):
        """Insert a new key-value pair or update the existing one."""
        index = self.find_key_index(key)
        if index == -1:
            self.entries.append([key, value])
        else:
            self.entries[index][1] = value

    def set_value(self, key, value):
        """Store a key-value pair in memory and append the operation to disk."""
        self.upsert_entry(key, value)

        with open(DB_FILE, "a", encoding="utf-8") as file:
            file.write(f"SET {key} {value}\n")
            file.flush()
            os.fsync(file.fileno())

    def get_value(self, key):
        """Return the value for a key, or an empty string if the key does not exist."""
        index = self.find_key_index(key)
        if index == -1:
            return ""
        return self.entries[index][1]

    def load_from_disk(self):
        """Replay the append-only log file to rebuild the in-memory index."""
        try:
            with open(DB_FILE, "r", encoding="utf-8") as file:
                for raw_line in file:
                    line = raw_line.strip()
                    if not line:
                        continue

                    parts = line.split(" ", 2)
                    if len(parts) != 3 or parts[0] != "SET":
                        continue

                    key = parts[1]
                    value = parts[2]
                    self.upsert_entry(key, value)
        except FileNotFoundError:
            pass
        except OSError:
            pass


def main():
    """Run the command-line interface for the key-value store."""
    store = KVStore()

    while True:
        try:
            command = input().strip()
        except EOFError:
            break

        if not command:
            continue

        if command.upper() == "EXIT":
            break

        parts = command.split(" ", 2)
        action = parts[0].upper()

        if action == "SET":
            if len(parts) != 3:
                print("ERROR")
                continue

            key = parts[1]
            value = parts[2]
            store.set_value(key, value)
            print("OK")

        elif action == "GET":
            if len(parts) != 2:
                print("ERROR")
                continue

            key = parts[1]
            print(store.get_value(key))

        else:
            print("ERROR")


if __name__ == "__main__":
    main()