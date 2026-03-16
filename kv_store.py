# Simple persistent key-value store without using Python dict/map
# Supports: SET <key> <value>, GET <key>, EXIT
# Data is stored in append-only file: data.db

DB_FILE = "data.db"


class KVStore:
    def __init__(self):
        # Store entries as a list of [key, value]
        self.entries = []
        self.load_from_disk()

    def find_key_index(self, key):
        # Linear search through our custom in-memory index
        for i in range(len(self.entries)):
            if self.entries[i][0] == key:
                return i
        return -1

    def set_value(self, key, value):
        # Update in-memory index
        index = self.find_key_index(key)
        if index == -1:
            self.entries.append([key, value])
        else:
            self.entries[index][1] = value

        # Append to disk immediately
        with open(DB_FILE, "a") as f:
            f.write(f"SET {key} {value}\n")
            f.flush()

    def get_value(self, key):
        index = self.find_key_index(key)
        if index == -1:
            return ""
        return self.entries[index][1]

    def load_from_disk(self):
        try:
            with open(DB_FILE, "r") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue

                    parts = line.split(" ", 2)
                    if len(parts) == 3 and parts[0] == "SET":
                        key = parts[1]
                        value = parts[2]

                        index = self.find_key_index(key)
                        if index == -1:
                            self.entries.append([key, value])
                        else:
                            self.entries[index][1] = value
        except FileNotFoundError:
            # First run: data.db does not exist yet
            pass


def main():
    store = KVStore()

    while True:
        try:
            command = input().strip()
        except EOFError:
            break

        if command == "":
            continue

        if command.upper() == "EXIT":
            break

        parts = command.split(" ", 2)
        action = parts[0].upper()

        if action == "SET":
            if len(parts) < 3:
                print("ERROR")
                continue

            key = parts[1]
            value = parts[2]
            store.set_value(key, value)
            print("OK")

        elif action == "GET":
            if len(parts) < 2:
                print("ERROR")
                continue

            key = parts[1]
            value = store.get_value(key)
            print(value)

        else:
            print("ERROR")


if __name__ == "__main__":
    main()