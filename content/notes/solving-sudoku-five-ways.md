---
title: Solving sudoku five ways, and why two of them agree
summary: Five sudoku solvers in one page, what a "guess" means, and why Dancing Links and logic plus guessing both need exactly 172 on Arto Inkala's puzzle.
site: Sudoku Solver
tags: Algorithms, JavaScript, Search
status: published
published: 2026-12-18
position: 7
---
Sudoku is a small problem with a big reputation. Every reader of a puzzle book knows the rules; almost nobody can say how a computer should solve one, or why some methods are millions of times faster than others on the same grid.

Sudoku Solver is a one-page answer to that question. It solves any puzzle with one of five methods, from brute force to Donald Knuth's Dancing Links, counts the guesses each one makes, replays the search square by square, and draws the whole search tree. This note explains how it is built, what a fair comparison between the methods needed, and one result that looks like a bug: two very different algorithms make exactly the same number of guesses on the hardest-known puzzle.

## The problem and the constraints

The goal was a page that teaches, not just a solver. A visitor should be able to type in a puzzle, pick a method, press Solve, and see *why* the answer took 172 guesses rather than 50,000.

That set four constraints:

- **Everything runs in the browser.** The puzzle never leaves the page, so there is no server to send it to. The whole app is one `index.html` of 820 lines: HTML, CSS and plain JavaScript, with no build step and nothing to install.
- **The numbers have to be comparable.** "Guesses" must mean the same thing for every method, or the comparison is meaningless.
- **It has to stay responsive.** Brute force can run for minutes on a hostile puzzle, so every solver needs a way to stop.
- **Every method is explained on its own page**, with plain steps, an everyday analogy, its Big-O and its numbers on the current puzzle.

## Five methods

All five share one model of the grid: 81 squares, numbered 0 to 80, each with 20 *peers* (the other squares in its row, column and box). They differ in which square they look at next and how much they work out before guessing.

| Method | Picks the next square… | Works out before guessing |
| --- | --- | --- |
| Brute force | in reading order | nothing |
| Smart guessing | with the fewest legal numbers | squares with one option fill themselves |
| Logic plus guessing | with the fewest candidates | naked and hidden singles, until nothing changes |
| Dancing Links | through the rule with the fewest ways to satisfy it | the same, as a side effect of the data structure |
| Logic only | — | naked and hidden singles; never guesses |

A *naked single* is a square with only one candidate left. A *hidden single* is a number that fits in only one square of a row, column or box. They are the two rules a beginner learns first, and they go a long way: logic alone finishes every easy puzzle in the test set.

**Dancing Links** looks at the problem differently. Sudoku becomes a table of 729 possible moves (9 numbers × 81 squares) and 324 rules: each square is filled once, and each number appears once in each row, column and box. Every move satisfies exactly four rules, so the table has 2,916 nodes. Solving the puzzle means picking 81 moves that satisfy every rule exactly once, which is Knuth's *exact cover* problem. The "dancing" is the trick that makes it fast: rows are taken out of doubly linked lists in a way that can be undone in constant time when the search backs up.

## What counts as a guess

Comparing methods by guesses only works if a guess means the same thing in each. Counting every number placed would be easy, but it would punish methods that fill forced squares one at a time, and make them look as if they were guessing constantly.

So one rule applies everywhere: **a guess is a choice made at a square or rule that had more than one option.** A forced move is not a guess, whichever method makes it.

In the code, that rule is a one-line condition in two of the solvers. Smart guessing counts only when the chosen square had more than one legal number (`if(bn>1){st.guesses++…}`), and Dancing Links counts only when the chosen rule had more than one move left (`if(m>1){st.guesses++…}`). Logic plus guessing needs no condition, because it only ever branches at a square with two or more candidates. Brute force counts every placement, because it has no notion of a forced move: that is what makes it brute.

The same rule drives the search-tree drawing. Every solver calls `TREE.in()` when it makes a guess and `TREE.out()` when it takes one back, so the tree shows only real choices, and its depth is the longest chain of guesses made on top of each other.

## Arto Inkala's puzzle

The default puzzle is Arto Inkala's, often called the world's hardest sudoku: 21 clues and 60 empty squares. Logic alone cannot place a single number in it; all 60 squares are still empty when it stops. Everything else has to search.

<figure class="diagram">
<svg viewBox="0 0 560 236" role="img" aria-label="Guesses on Arto Inkala's puzzle, on a log scale: brute force 49,558; smart guessing 1,850; logic plus guessing 172; Dancing Links 172; logic only gets stuck.">
  <text class="label small muted" x="150" y="14">1</text>
  <text class="label small muted" x="222" y="14">10</text>
  <text class="label small muted" x="290" y="14">100</text>
  <text class="label small muted" x="356" y="14">1,000</text>
  <text class="label small muted" x="422" y="14">10,000</text>
  <path class="edge dash" d="M150 22V214M218 22V214M286 22V214M354 22V214M422 22V214"/>
  <text class="label" x="140" y="47" text-anchor="end">Brute force</text>
  <rect class="box" x="150" y="30" width="319" height="26" rx="4"/>
  <text class="label mono" x="477" y="47">49,558</text>
  <text class="label" x="140" y="87" text-anchor="end">Smart guessing</text>
  <rect class="box" x="150" y="70" width="222" height="26" rx="4"/>
  <text class="label mono" x="380" y="87">1,850</text>
  <text class="label" x="140" y="127" text-anchor="end">Logic + guessing</text>
  <rect class="box accent" x="150" y="110" width="152" height="26" rx="4"/>
  <text class="label mono" x="310" y="127">172</text>
  <text class="label" x="140" y="167" text-anchor="end">Dancing Links</text>
  <rect class="box accent" x="150" y="150" width="152" height="26" rx="4"/>
  <text class="label mono" x="310" y="167">172</text>
  <text class="label" x="140" y="207" text-anchor="end">Logic only</text>
  <rect class="box ghost" x="150" y="190" width="40" height="26" rx="4"/>
  <text class="label mono" x="198" y="207">stuck, 60 squares left</text>
</svg>
<figcaption>Guesses on Inkala's puzzle, log scale. Brute force goes 60 guesses deep, smart guessing 21, the two 172s both 13.</figcaption>
</figure>

Smart guessing needs 27 times fewer guesses than brute force, from one idea: try the square with the fewest options first. Adding hidden singles cuts that by another factor of ten. And then two methods with nothing in common in their code, one built on candidate lists and the other on a table of linked lists, land on exactly 172 guesses, both 13 deep.

## Why two different methods both need 172

It looks like a bug, so it was checked as one. The two solvers were run again with a log of every guess, as a square and a number. On Inkala's puzzle the two logs are identical: the same 172 guesses, in the same order. The same was true on all 328 puzzles tried: the 24 test puzzles, the 4 examples and 300 freshly generated ones.

They agree because, on a real puzzle, they are the same search wearing different clothes. Three things line up.

**1. They deduce the same things before they guess.** In Dancing Links, a rule with only one move left is a forced move, and it is taken without counting a guess. A *square* rule with one move left is a naked single. A *row, column or box* rule ("the 5 in row 3") with one move left is a hidden single. Taking forced moves until none are left reaches the same position that logic plus guessing reaches by crossing off candidates. Dead ends match too: a rule with no moves left is a square with no candidates, or a number with nowhere to go.

<figure class="diagram">
<svg viewBox="0 0 560 210" role="img" aria-label="The same deductions in two views. A square with one candidate is a square rule with one move. A number with one place in a row is a row rule with one move. Both are forced moves, not guesses.">
  <text class="label small muted" x="130" y="14" text-anchor="middle">Logic plus guessing</text>
  <text class="label small muted" x="430" y="14" text-anchor="middle">Dancing Links</text>
  <rect class="box" x="0" y="26" width="260" height="56" rx="10"/>
  <text class="label" x="130" y="50" text-anchor="middle">Naked single</text>
  <text class="label mono" x="130" y="68" text-anchor="middle">square r4c2: only 7 is left</text>
  <path class="edge" d="M262 54H296" marker-end="url(#arrow-s1)"/>
  <rect class="box" x="300" y="26" width="260" height="56" rx="10"/>
  <text class="label" x="430" y="50" text-anchor="middle">Square rule, one move</text>
  <text class="label mono" x="430" y="68" text-anchor="middle">"fill r4c2": only r4c2=7</text>
  <rect class="box" x="0" y="98" width="260" height="56" rx="10"/>
  <text class="label" x="130" y="122" text-anchor="middle">Hidden single</text>
  <text class="label mono" x="130" y="140" text-anchor="middle">row 3: the 5 fits only in c8</text>
  <path class="edge" d="M262 126H296" marker-end="url(#arrow-s1)"/>
  <rect class="box" x="300" y="98" width="260" height="56" rx="10"/>
  <text class="label" x="430" y="122" text-anchor="middle">Row rule, one move</text>
  <text class="label mono" x="430" y="140" text-anchor="middle">"a 5 in row 3": only r3c8=5</text>
  <rect class="box ok" x="120" y="170" width="320" height="38" rx="10"/>
  <text class="label" x="280" y="194" text-anchor="middle">Forced either way: placed, never counted</text>
  <defs><marker id="arrow-s1" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path class="arrowhead" d="M0 0 10 5 0 10z"/></marker></defs>
</svg>
<figcaption>Every deduction logic plus guessing makes is a rule with one move left in Dancing Links.</figcaption>
</figure>

**2. They guess at the same place.** When nothing is forced, logic plus guessing picks the first square, in reading order, with the fewest candidates. Dancing Links picks the first rule with the fewest moves, and its rules are numbered with the 81 square rules first. So whenever some square is down to the fewest options, which on a puzzle with one answer is almost always a square with two, both choose the same square.

**3. They try the numbers in the same order,** smallest first, and both count a guess only at a real choice.

Same position, same square, same order, same rule for counting: the trees are the same tree, so the counts are the same count. What differs is the work behind each guess. Logic plus guessing copies 81 candidate sets at every guess and works out a whole round of deductions in one step; Dancing Links places each forced move separately and unlinks it again when backing up. On Inkala's puzzle that is 162 retreats for one and 1,723 for the other, behind the same 172 guesses.

The agreement has a limit, and finding it confirmed the explanation. On grids with very few clues and many possible answers, no square may be down to two options while some rule is: "the 5 in row 3 can go in only two places". Dancing Links then branches on that rule instead of a square, and the two searches part ways. On 100 grids with only about one square in eight filled, 1,895 of Dancing Links' 3,562 guesses were made on row, column or box rules, and the counts differed on every grid. On the 300 generated puzzles with one answer each, it never happened once.

## Keeping it fast and fair

A few smaller decisions made the numbers trustworthy:

- **Every solver has a step limit.** After 4 million steps a solver gives up and says so, rather than freezing the page. Brute force hits it on one of the 12 hard test puzzles.
- **Short runs are timed by repeating them.** A solve that takes less than a millisecond can't be timed once, so a quick run is repeated for a short window (30 ms on the solver page), up to 200 times, and averaged.
- **Bit masks for candidates.** Smart guessing keeps one 9-bit mask per row, column and box; candidates for a square are one OR and one NOT. Logic plus guessing keeps one mask per square.
- **The replay and the tree are capped.** "Watch it solve" records up to 300,000 steps and plays them at 2 to 60,000 steps a second. The tree drawing keeps the first 60,000 guesses and says so when there were more.
- **The averages run in the background,** in 40 ms slices between frames, so the explanation pages appear at once and the table fills in.

Over the 24 test puzzles (12 easy, 12 hard), the averages are:

| Method | Easy: avg guesses | Hard: avg guesses | Hard puzzles solved |
| --- | ---: | ---: | ---: |
| Brute force | 668.7 | 29,059.9 | 11 of 12 |
| Smart guessing | 1.1 | 31.8 | 12 of 12 |
| Logic plus guessing | 0 | 2.9 | 12 of 12 |
| Dancing Links | 0 | 2.9 | 12 of 12 |
| Logic only | 0 | — | 0 of 12 |

Times depend on the device, so the app measures them on the visitor's own machine rather than printing a number from the developer's.

## New puzzles, graded by the solver

The page can also make new puzzles at four levels. It fills a random complete grid, then removes clues in symmetric pairs, keeping a removal only if the puzzle still has exactly one answer (smart guessing, told to stop at the second solution, checks that).

Difficulty is graded by how the solvers cope, not by counting clues alone. Easy and Medium are puzzles that logic alone finishes, at about 38 and 28 clues. Hard needs 1 to 4 guesses from logic plus guessing; Brutal needs 7 or more. For the two guessing levels the generator keeps trying for up to 1.5 seconds; for Brutal it falls back to the hardest puzzle it found.

## The Big-O, honestly

Every method that always finishes is exponential in the worst case: sudoku is NP-complete, and with m empty squares there are up to 9<sup>m</sup> combinations. The explanation pages put each method's cost as *steps × cost per step*: brute force pays O(n) per step, Dancing Links O(n³), logic plus guessing O(n⁴), and all three share the same O(n<sup>m</sup>) worst case.

So the smart methods don't win by a better worst case. They win by pruning: doing more work per step so that they need astronomically fewer steps. At a billion tries a second, the 9<sup>60</sup> combinations of a 60-blank grid would take about 6 × 10<sup>40</sup> years. Logic plus guessing needs 172 guesses.

## What's next

- **Harder human techniques.** Logic only stops at naked and hidden singles, so it is stuck on every hard puzzle. Pairs, pointing and X-wing would let it finish more of them, and grade difficulty by the hardest technique a puzzle needs.
- **Self-hosted font.** The page loads its typeface from a font service; serving the font file itself would make the page work with no outside requests at all.
