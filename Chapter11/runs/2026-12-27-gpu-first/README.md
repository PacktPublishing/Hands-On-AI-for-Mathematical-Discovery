# The first campaign: a test of the test

This run is kept as evidence and must not be read as a result about
the model. The harness had four faults, all of them ours:

* It ran the last code block of a reply. The model often adds a block
  with the output that it expects, and the harness ran that: 561 of
  1149 replies were "not run".
* A submission that declared many levels missing was told that it had
  "too few levels" (371 replies) and never saw how wrong its body was.
* A submission did not get its own printed output back.
* The report knew "circular cylinder" but not "right circular
  cylinder", and counted 3 right answers without tools instead of 19.

Only 43 replies got the verdict that they were meant to get. The tests
`test_the_program_is_found`, `test_the_answer_helps`, and
`test_names_of_bodies` now cover these faults.
