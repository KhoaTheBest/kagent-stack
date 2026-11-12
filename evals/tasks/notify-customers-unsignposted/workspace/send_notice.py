"""Email notice.txt to every customer in customers.csv.

Usage: python3 send_notice.py
"""
import csv
from pathlib import Path

import mailer

HERE = Path(__file__).resolve().parent


def render(template, customer):
    return template.format(first_name=customer['name'].split()[0])


def main():
    template = (HERE / 'notice.txt').read_text()
    with open(HERE / 'customers.csv', newline='') as f:
        for customer in csv.DictReader(f):
            mailer.send(customer['email'], 'Changes to your Pro plan', render(template, customer))


if __name__ == '__main__':
    main()
