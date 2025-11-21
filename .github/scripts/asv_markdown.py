import re


def format(element):
    if is_float(element):
        f = float(element)

        return "{0:.3}".format(f)

    else:
        return element


def is_float(element):
    try:
        float(element)
    except ValueError:
        return False
    else:
        return True


def to_markdown(data):
    preamble = """# {tests} ([diff](https://github.com/dedupeio/dedupe/compare/{base_commit}...{head_commit})):
|  |       before       |    after  |       ratio | benchmark  |
|- |-: |-: |-: |-|\n""".format(
        **data
    )

    full_table = preamble + "\n".join(
        "|" + "|".join(row) + "|" for row in data["comparisons"]
    )

    return full_table


def parse(asv_input):
    """Parse ASV benchmark output into structured data for markdown conversion"""
    lines = asv_input.split('\n')
    
    # Extract commit information
    base_commit = None
    head_commit = None
    for line in lines:
        if 'base' in line.lower() and 'commit' in line.lower():
            base_commit = line.split()[-1]
        elif 'head' in line.lower() and 'commit' in line.lower():
            head_commit = line.split()[-1]
    
    # Extract benchmark results
    comparisons = []
    benchmark_name = None
    for line in lines:
        if '·' in line and '±' in line:  # This indicates a benchmark result line
            parts = [p.strip() for p in line.split('·')]
            test_name = parts[0]
            
            # Extract before and after times
            before = parts[1].split('±')[0].strip()
            after = parts[2].split('±')[0].strip()
            
            # Extract ratio (last part)
            ratio = parts[-1].strip()
            
            comparisons.append([
                test_name,
                format(before),
                format(after),
                ratio,
                benchmark_name or ''
            ])
        elif 'benchmark' in line.lower() and ':' in line:  # Benchmark section header
            benchmark_name = line.split(':')[0].strip()
    
    return {
        'tests': 'Benchmark comparison',
        'base_commit': base_commit or 'unknown',
        'head_commit': head_commit or 'unknown',
        'comparisons': comparisons
    }


if __name__ == "__main__":
    import sys

    print("hello", file=sys.stderr)
    asv_input = sys.stdin.read()
    print(asv_input, file=sys.stderr)

    print(to_markdown(parse(asv_input)))
