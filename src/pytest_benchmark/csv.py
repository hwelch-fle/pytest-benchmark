"""
..
  PYTEST_DONT_REWRITE
"""

import csv
import logging
import operator
from pathlib import Path

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Iterable

    from .table import ComputedBench
else:
    ComputedBench = dict
    Iterable = type('_it', (object,), {'__getitem__', lambda: None})


class CSVResults:
    def __init__(self, columns: list[str], sort: str, logger: logging.Logger):
        self.columns = columns
        self.sort = sort
        self.logger = logger

    def render(self, output_file: Path | str, groups: Iterable[tuple[str, Iterable[ComputedBench]]]):
        output_file = Path(output_file)
        output_file.parent.mkdir(exist_ok=True, parents=True)

        if not output_file.suffix:
            output_file = output_file.with_suffix('.csv')
        with output_file.open('w') as stream:
            writer = csv.writer(stream)
            params: list[str] = sorted(
                {param for _group, benchmarks in groups for benchmark in benchmarks for param in benchmark.get('params', {}) or ()}
            )
            writer.writerow(
                [
                    'name',
                ]
                + [f'param:{p}' for p in params]
                + self.columns
            )

            for _, benchmarks in groups:
                benchmarks = sorted(benchmarks, key=operator.itemgetter(self.sort))

                for bench in benchmarks:
                    fullname = bench.get('fullname', '???')
                    row = [bench.get('fullfunc', fullname)]
                    bench_params = bench.get('params', {})
                    bench_params = bench_params if bench_params is not None else {}
                    row.extend(bench_params.get(param, '') for param in params)
                    row.extend(bench.get(prop, '???') for prop in self.columns)
                    writer.writerow(row)
        self.logger.info(f'Generated csv: {output_file}', bold=True)  # type: ignore
