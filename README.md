# Proto Responsive Review Receipt

An independent portfolio prototype inspired by [Proto’s design IDE](https://www.ycombinator.com/companies/proto), not a Proto integration. Proto already maps user flows and generates empty, error, and loading states. This project asks a narrower handoff question: which required state-and-viewport combinations have a review capture from this revision?

Requires Python 3.10+, no dependencies or network:

    python main.py demo.json
    python -B -m unittest -v

The fictional search screen has six required cells. Four are covered, the mobile empty preview is stale (r6 versus r7), and the mobile error preview is missing. Result: HOLD. Exit 0 = READY, 1 = HOLD, 2 = invalid input.

Supply a nonempty explicitly chosen list of required state/width pairs. Width is an exact integer CSS pixel count. Each capture records a state, width, revision and capture ID; all text identifiers are case-sensitive. A repeated identical record is harmless; distinct current capture IDs in the same required cell are held as a conflict instead of arbitrarily choosing. Out-of-plan cells are counted but cannot satisfy requirements. A capture ID is an opaque identifier: the tool neither reads images nor verifies their rendering, accessibility, authenticity, or visual quality.
