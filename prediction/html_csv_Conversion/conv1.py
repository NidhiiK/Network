import csv

# File paths
input_file = "data/rsrp_353.html"  # Replace with your HTML file name
output_file = "output.csv"

# Read the HTML file
with open(input_file, "r") as file:
    lines = file.readlines()

# Parse and prepare data for CSV
data = []
for line in lines:
    # Strip whitespace and skip empty lines
    line = line.strip()
    if line:
        # Split the line by spaces into Date, Time, Value1, Value2
        parts = line.split()
        if len(parts) == 4:
            data.append(parts)

# Write to CSV
with open(output_file, "w", newline="") as csvfile:
    writer = csv.writer(csvfile)
    # Write header row
    writer.writerow(["Date", "Time", "Value1", "Value2"])
    # Write data rows
    writer.writerows(data)

print(f"Data has been successfully written to {output_file}")
