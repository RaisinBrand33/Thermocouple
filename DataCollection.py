import subprocess
import csv
import sys

def read_data(output_file="thermocouple.csv")
    try:
        with open(output_file, mode="w", newline="") as csvfile:
            writer=csv.writer(csvfile)
