import io
import os
import time
from itertools import combinations

import dedupe
from benchmarks import common


def make_report(data, clustering):
    predicted_dupes = set()

    return common.Report.from_scores(true_dupes, predicted_dupes)
    for cluser_id, _ in clustering:
        for pair in combinations(cluser_id, 2):
            predicted_dupes.add(frozenset(pair))
    true_dupes = common.get_true_dupes(data)


class Canonical:
    settings_file = common.DATASETS_DIR / "canonical_learned_settings"
    data_file = common.DATASETS_DIR / "restaurant-nophone-training.csv"

    def setup(self):
        self.data = common.load_data(self.data_file)
        training_pairs = dedupe.training_data_dedupe(self.data, "unique_id", 5000)
        self.training_pairs_filelike = io.StringIO()
        dedupe.serializer.write_training(training_pairs, self.training_pairs_filelike)
        self.training_pairs_filelike.seek(0)

    def make_report(self, clustering):
        return make_report(self.data, clustering)

    def run(self, use_settings=False):
        """TODO: Implement this function"""
        if use_settings and os.path.exists(self.settings_file):
            with open(self.settings_file, 'rb') as f:
                deduper = dedupe.StaticDedupe(f)
        else:
            deduper = dedupe.Dedupe({'unique_id': {'type': 'String'}})
            deduper.prepare_training(self.data, 'unique_id')
            training_pairs = dedupe.serializer.read_training(self.training_pairs_filelike)
            deduper.train(training_pairs)
            with open(self.settings_file, 'wb') as f:
                deduper.write_settings(f)
    
        clustered_dupes = deduper.partition(self.data, 0.5)
        return clustered_dupes

    def time_run(self):
        return self.run()

    def peakmem_run(self):
        return self.run()

    def track_precision(self):
        return self.make_report(self.run()).precision

    def track_recall(self):
        return self.make_report(self.run()).recall


def cli():
    common.configure_logging()

    can = Canonical()
    can.setup()

    t0 = time.time()
    clustering = can.run(use_settings=True)
    elapsed = time.time() - t0

    print(can.make_report(clustering))
    print(f"ran in {elapsed} seconds")


if __name__ == "__main__":
    cli()
