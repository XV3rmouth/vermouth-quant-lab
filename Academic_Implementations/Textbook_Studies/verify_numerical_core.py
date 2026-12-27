"""Independent, small analytical checks of the new financial-ML exercises."""
import ast
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent / "Machine_Learning_for_Asset_Managers"


def load_functions(chapter, names):
    path = ROOT / f"Chapter_{chapter}" / "Examples.ipynb"
    notebook = json.loads(path.read_text(encoding="utf-8"))
    namespace = {"np": np}
    definitions = []
    for cell in notebook["cells"]:
        if cell["cell_type"] == "code":
            source = cell["source"]
            source = "".join(source) if isinstance(source, list) else source
            definitions.extend(node for node in ast.parse(source).body
                               if isinstance(node, ast.FunctionDef) and node.name in names)
    if {node.name for node in definitions} != set(names):
        raise AssertionError(f"Missing checked functions: {chapter}")
    exec(compile(ast.Module(body=definitions, type_ignores=[]), str(path), "exec"), namespace)
    return namespace


def main():
    completed = []

    chapter = load_functions("02", {"spectral_floor", "remove_direction"})
    np.testing.assert_allclose(chapter["spectral_floor"](np.diag([0.04, 2.0]), 0.2),
                               np.diag([0.2, 2.0]), atol=1e-12)
    vector = np.array([3.0, 4.0])
    residual = chapter["remove_direction"](np.array([[3.0, 4.0], [4.0, -3.0]]), vector)
    np.testing.assert_allclose(residual, [[0.0, 0.0], [4.0, -3.0]], atol=1e-12)
    np.testing.assert_array_equal(vector, [3.0, 4.0])
    completed.append("02: known eigenvalues and orthogonal projection")

    chapter = load_functions("03", {"discrete_information"})
    first = [0, 0, 1, 1]
    independent = chapter["discrete_information"](first, [0, 1, 0, 1])
    identical = chapter["discrete_information"](first, first)
    np.testing.assert_allclose(independent, [np.log(2), np.log(2), 0, 2 * np.log(2)], atol=1e-12)
    np.testing.assert_allclose(identical, [np.log(2), np.log(2), np.log(2), 0], atol=1e-12)
    completed.append("03: exact balanced binary probability tables")

    chapter = load_functions("04", {"correlation_distance"})
    correlation = np.array([[1.0, -1.0, 0.0], [-1.0, 1.0, 0.0], [0.0, 0.0, 1.0]])
    c = 1 / np.sqrt(2)
    np.testing.assert_allclose(chapter["correlation_distance"](correlation),
                               [[0, 1, c], [1, 0, c], [c, c, 0]], atol=1e-12)
    completed.append("04: known correlation-distance geometry")

    chapter = load_functions("05", {"fit_linear_trend", "choose_window"})
    series = np.array([3.0, 5.0, 5.5, 7.5, 9.0, 10.8, 12.0])
    slope, statistic = chapter["fit_linear_trend"](series)
    expected_slope = np.polyfit(np.arange(len(series)), series, 1)[0]
    np.testing.assert_allclose(slope, expected_slope, atol=1e-12)
    end, availability, direction = chapter["choose_window"](series, 1, (3, 4, 6))
    assert 3 <= end <= availability == 6 and direction == 1 and statistic > 0
    try:
        chapter["choose_window"](series, 3, (3, 6))
    except ValueError:
        pass
    else:
        raise AssertionError("Incomplete forward window accepted")
    completed.append("05: slope and forward-label availability")

    chapter = load_functions("06", {"permute_columns"})
    grid = np.arange(12).reshape(3, 4)
    expected = grid.copy()
    expected[:, :2] = grid[[2, 0, 1], :2]
    shuffled = chapter["permute_columns"](grid, [0, 1], [2, 0, 1])
    np.testing.assert_array_equal(shuffled, expected)
    np.testing.assert_array_equal(grid, np.arange(12).reshape(3, 4))
    completed.append("06: joint permutation preserves paired rows and source input")

    chapter = load_functions("07", {"group_allocation"})
    weights, budget, inside = chapter["group_allocation"](np.diag([4.0, 4.0, 1.0]), [0, 0, 1])
    np.testing.assert_allclose(budget, [1/3, 2/3])
    np.testing.assert_allclose(weights, [1/6, 1/6, 2/3])
    np.testing.assert_allclose(inside.sum(axis=0), 1)
    completed.append("07: analytical two-group exposure and weights")

    chapter = load_functions("08", {"independent_family_error"})
    probability = chapter["independent_family_error"]
    np.testing.assert_allclose([probability(0, 10), probability(0.1, 1), probability(0.1, 3)],
                               [0, 0.1, 1 - 0.9**3], atol=1e-12)
    assert probability(0.05, 20) > probability(0.05, 2)
    completed.append("08: independent-test familywise probability")

    for name in completed:
        print("[PASS]", name, flush=True)
    print(f"NUMERICAL_CORE_CHECKS={len(completed)}", flush=True)


if __name__ == "__main__":
    main()
