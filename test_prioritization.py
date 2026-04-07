"""
test_prioritization.py
=======================

This module provides simple test‭suite prioritization and reduction
algorithms.  It is intended as a demonstrative example that can be
executed quickly without pulling in the full Defects4J infrastructure.

In practice, researchers often use coverage information from real
projects (like those in the Defects4J dataset) to guide their
prioritization strategies.  For example, coverage‭based test case
prioritization picks tests that cover the most uncovered statements
first, which can reveal faults sooner when tests are executed in
priority order.  A related problem is test suite reduction: given a
set of tests that collectively cover some elements (statements,
methods, branches, etc.), we want to find a smaller subset of tests
whose union of coverage still covers all elements of interest.

Here we model a tiny test suite and its coverage as Python data
structures and implement two algorithms:

1. **Additional Greedy Prioritization** — repeatedly select the test
   case that covers the largest number of statements not yet covered.
   This heuristic is often used because it quickly yields good APFD
   (Average Percentage of Faults Detected) scores in empirical
   studies【69891468681556†L1435-L1543】.

2. **Minimal Set Cover Reduction** — iteratively choose tests that
   cover the most uncovered statements until all statements are
   covered.  This is the classic greedy approximation to the set
   cover problem.

Running this script prints the prioritized order of tests and the
reduced test suite for a small synthetic example.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Set, Tuple


@dataclass
class TestCase:
    """Representation of a test case and the statements it covers."""
    name: str
    coverage: Set[int]


def additional_greedy_prioritization(test_cases: List[TestCase]) -> List[TestCase]:
    """Prioritize test cases using the additional greedy algorithm.

    Args:
        test_cases: List of TestCase objects.

    Returns:
        A new list of test cases ordered by priority (highest priority
        first).
    """
    remaining = test_cases.copy()
    prioritized: List[TestCase] = []
    covered: Set[int] = set()

    while remaining:
        # Compute additional coverage provided by each remaining test
        best_case = None
        best_additional = -1
        for case in remaining:
            additional = len(case.coverage - covered)
            if additional > best_additional:
                best_additional = additional
                best_case = case
        if best_case is None:
            # No additional coverage, append the rest arbitrarily
            prioritized.extend(remaining)
            break
        # Update
        prioritized.append(best_case)
        covered.update(best_case.coverage)
        remaining.remove(best_case)
    return prioritized


def greedy_set_cover(test_cases: List[TestCase]) -> List[TestCase]:
    """Reduce the test suite using a greedy approximation to set cover.

    Args:
        test_cases: List of TestCase objects.

    Returns:
        A list of test cases forming a reduced suite that covers all
        statements covered by the original suite.
    """
    # Determine the universe of elements to cover
    universe: Set[int] = set()
    for case in test_cases:
        universe.update(case.coverage)

    remaining = test_cases.copy()
    selected: List[TestCase] = []
    covered: Set[int] = set()

    while covered != universe and remaining:
        # select test that covers the most uncovered elements
        best_case = None
        best_additional = -1
        for case in remaining:
            additional = len(case.coverage - covered)
            if additional > best_additional:
                best_additional = additional
                best_case = case
        if best_case is None or best_additional == 0:
            # Cannot cover more; break to avoid infinite loop
            break
        selected.append(best_case)
        covered.update(best_case.coverage)
        remaining.remove(best_case)
    return selected


def _example_suite() -> List[TestCase]:
    """Create a small synthetic test suite used for demonstration.

    The universe of statements is {1, 2, 3, 4, 5, 6}.  Five test
    cases cover overlapping subsets of these statements.
    """
    return [
        TestCase("t1", {1, 2, 3}),
        TestCase("t2", {2, 4}),
        TestCase("t3", {3, 5}),
        TestCase("t4", {4, 5, 6}),
        TestCase("t5", {6}),
    ]


def main():
    suite = _example_suite()
    prioritized = additional_greedy_prioritization(suite)
    reduced = greedy_set_cover(suite)

    print("Prioritized order (Additional Greedy):")
    print([case.name for case in prioritized])
    print()
    print("Reduced test suite (Greedy Set Cover):")
    print([case.name for case in reduced])


if __name__ == "__main__":
    main()
