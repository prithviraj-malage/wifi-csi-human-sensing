import csv
import re
import math
import statistics
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

WINDOW_SIZE = 100

def load_data(filename):
    values = []

    with open(filename, newline="") as f:
        reader = csv.reader(f)
        next(reader)

        for row in reader:
            match = re.search(r'\[([^\]]+)\]', row[1])

            if not match:
                continue

            nums = [int(x) for x in re.findall(r'-?\d+', match.group(1))]

            if len(nums) < 4:
                continue

            amplitudes = [
                math.sqrt(nums[i]**2 + nums[i+1]**2)
                for i in range(0, len(nums)-1, 2)
            ]

            if amplitudes:
                values.append(statistics.mean(amplitudes))

    return values


def analyse_windows(filename):
    values = load_data(filename)
    variations = []

    for i in range(0, len(values), WINDOW_SIZE):
        window = values[i:i + WINDOW_SIZE]

        if len(window) >= 20:
            variations.append(statistics.stdev(window))

    return variations


datasets = {
    "Empty Room 1": "empty_room.csv",
    "Empty Room 2": "empty_room_2.csv",
    "Movement 1": "human_movement.csv",
    "Movement 2": "human_movement_2.csv",
    "Standing 1": "human_standing.csv",
    "Standing 2": "human_standing_2.csv"
}

plt.figure(figsize=(12, 6))

for label, filename in datasets.items():
    variations = analyse_windows(filename)
    plt.plot(variations, label=label)

plt.title("Wi-Fi CSI Window Variation Comparison")
plt.xlabel("Window Number (100 packets per window)")
plt.ylabel("Signal Variation (Standard Deviation)")
plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig("csi_window_comparison.png")

print("Graph saved as csi_window_comparison.png")