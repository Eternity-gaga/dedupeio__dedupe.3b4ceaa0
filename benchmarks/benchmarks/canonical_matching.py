import io
import os
import time

import dedupe
from benchmarks import common


def get_true_dupes(data):
    data_1, data_2 = data
    all_data = data_1.copy()
    all_data.update(data_2)
    return common.get_true_dupes(all_data)


def make_report(data, clustering):
    true_dupes = get_true_dupes(data)
    predicted_dupes = {frozenset(pair) for pair, _ in clustering}
    return common.Report.from_scores(true_dupes, predicted_dupes)


class Matching:
    settings_file = (common.DATASETS_DIR /
        'canonical_data_matching_learned_settings')
    data_1_file = common.DATASETS_DIR / 'restaurant-1.csv'
    data_2_file = common.DATASETS_DIR / 'restaurant-2.csv'
    params = [{'threshold': 0.5}, {'threshold': 0.5, 'constraint':
        'many-to-one'}]
    param_names = ['kwargs']

    def setup(self, kwargs):
        """Load data and initialize matcher"""
        self.data_1 = common.read_data(self.data_1_file)
        self.data_2 = common.read_data(self.data_2_file)
        self.matcher = dedupe.RecordLink(kwargs)
        if os.path.exists(self.settings_file):
            with open(self.settings_file, 'rb') as f:
                self.matcher.prepare_training(
                    self.data_1, self.data_2, f)
        else:
            self.matcher.prepare_training(self.data_1, self.data_2)

    def run(self, kwargs, use_settings=False):
        """Run the matching operation"""
        if use_settings and os.path.exists(self.settings_file):
            with open(self.settings_file, 'rb') as f:
                self.matcher = dedupe.RecordLink(kwargs)
                self.matcher.prepare_training(
                    self.data_1, self.data_2, f)
        return self.matcher.match(self.data_1, self.data_2, kwargs.get('threshold', 0.5))

    def make_report(self, clustering):
        """Generate performance report"""
        return make_report((self.data_1, self.data_2), clustering)

    def time_run(self, kwargs):
        """Measure execution time"""
        self.setup(kwargs)
        return timeit.timeit(
            lambda: self.run(kwargs),
            number=1
        )

    def peakmem_run(self, kwargs):
        """Measure peak memory usage"""
        self.setup(kwargs)
        return common.peakmem(lambda: self.run(kwargs))

    def track_precision(self, kwargs):
        """Track precision metric"""
        clustering = self.run(kwargs)
        report = self.make_report(clustering)
        return report.precision

    def track_recall(self, kwargs):
        """Track recall metric"""
        clustering = self.run(kwargs)
        report = self.make_report(clustering)
        return report.recall


def cli():
    common.configure_logging()

    m = Matching()
    for kwargs in m.params:
        m.setup(kwargs)
        print()
        print(f"running with kwargs: {kwargs}")
        t0 = time.time()
        clustering = m.run(kwargs=kwargs, use_settings=True)
        elapsed = time.time() - t0

        print(m.make_report(clustering))
        print(f"ran in {elapsed} seconds")


if __name__ == "__main__":
    cli()
