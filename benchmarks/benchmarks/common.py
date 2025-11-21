import csv
import logging
import optparse
import re
from dataclasses import dataclass
from itertools import groupby
from pathlib import Path

DATASETS_DIR = Path(__file__).parent / "datasets"


def pre_process(column):
    column = re.sub("  +", " ", column)
    column = re.sub("\n", " ", column)
    column = column.strip().strip('"').strip("'").lower()
    if not column:
        column = None
    return column


def load_data(pathlike):
    """TODO: Implement this function"""
    data = {}
    with open(pathlike, newline='', encoding='utf-8') as csvfile:
        reader = csv.reader(csvfile)
        next(reader)  # Skip header row
        for row in reader:
            if not row:  # Skip empty rows
                continue
            record_id = row[0]
            processed_row = [pre_process(col) for col in row[1:]]
            data[record_id] = {
                "unique_id": processed_row[0],
                "name": processed_row[1],
                "address": processed_row[2],
                "city": processed_row[3],
                "cuisine": processed_row[4],
            }
    return data


def configure_logging() -> None:
    optp = optparse.OptionParser()
    optp.add_option(
        "-v",
        "--verbose",
        dest="verbose",
        action="count",
        help="Increase verbosity (specify multiple times for more)",
    )
    opts, _ = optp.parse_args()
    log_level = logging.WARNING
    if opts.verbose:
        if opts.verbose == 1:
            log_level = logging.INFO
        elif opts.verbose >= 2:
            log_level = logging.DEBUG
    logging.basicConfig(level=log_level)


def get_true_dupes(data: dict) -> set:
    duplicates = set()
    for _, pair in groupby(
        sorted(data.items(), key=lambda x: x[1]["unique_id"]),
        key=lambda x: x[1]["unique_id"],
    ):
        pair_l = list(pair)
        if len(pair_l) == 2:
            a, b = pair_l
            duplicates.add(frozenset((a[0], b[0])))
    return duplicates


@dataclass
class Report:
    # TODO add more and replace calculations with sklearn
    n_true: int
    n_found: int
    precision: float
    recall: float

    @classmethod
    def from_scores(cls, true_dupes: set, found_dupes: set):
        true_positives = found_dupes.intersection(true_dupes)

        n_true = len(true_dupes)
        n_found = len(found_dupes)
        precision = len(true_positives) / n_found
        recall = len(true_positives) / n_true

        return cls(n_true, n_found, precision, recall)
