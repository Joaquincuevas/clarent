# fixtures: fix catastrophic performance problem in `reorder_items`

Source: https://github.com/pytest-dev/pytest/pull/12409 (merged 2024-06-04, author bluetech). Text copied verbatim from the pull request description for evaluation.

First commit is a cleanup commit (no functional changes intended).

The second commit fixes #12355.

In the issue, it was reported that the `reorder_items` has quadratic (or worse...) behavior with certain simple parametrizations. After some debugging I found that the problem happens because the "Fix items_by_argkey order" loop keeps adding the same item to the deque, and it reaches epic sizes which causes the slowdown.

I don't claim to understand how the `reorder_items` algorithm works, but if as far as I understand, if an item already exists in the deque, the correct thing to do is to move it to the front. Since a deque doesn't have such an (efficient) operation, this switches to `OrderedDict` which can efficiently append from both sides, deduplicate and move to front.
