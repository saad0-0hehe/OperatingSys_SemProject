# Git and Collaboration Workflow

## Course requirement
The brief requires:
- At least 30 genuine commits.
- Commits on at least 8 different days.
- Each team member authors at least 35% of commits.
- No single commit adds more than 15% of final code.
- A single machine may be used to push commits from different configured accounts.
- Change request A and B must be committed with tags `crA` and `crB`.
- Final commit must be tagged `final` before the repository freeze.

Do not fake dates, identities, contributions, or commit history. The percentages are strict: with three people, 35% each is mathematically impossible if measured as a share of the same total (three shares would exceed 100%). Ask the instructor how this is intended to be interpreted; see `OPEN_QUESTIONS.md`.

## Branching
Suggested branches:
- `main`: stable integrated version.
- `member1-core-scheduler`
- `member2-sync-banker`
- `member3-memory-analysis`

Each member should commit on their own branch and open a pull request or merge request. If the course requires a shared branch workflow, preserve the same ownership discipline.

## Commit habits
Prefer focused commits such as:
- `feat(pcb): add process state model`
- `feat(scheduler): implement FCFS tick simulation`
- `test(scheduler): cover RR quantum boundary`
- `feat(sync): add bounded buffer with semaphores`
- `feat(banker): implement safety check`
- `feat(memory): add best-fit allocation`
- `feat(probe): collect proc status metrics`
- `feat(bench): generate seeded workloads`
- `docs: explain shell commands`

Do not bundle an entire module, tests, plots, and report into one huge commit. Keep each commit understandable and reviewable.

## Integration
1. Pull latest `main`.
2. Rebase or merge your feature branch carefully.
3. Run your module tests.
4. Open a PR with summary, tests run, and screenshots/output if relevant.
5. Reviewer checks correctness, readability, constraints, and tests.
6. Merge only after resolving conflicts.

## Change requests
When instructor releases CR-A/CR-B:
1. Save the exact request text in a private/team-approved project note.
2. Identify affected modules and acceptance criteria.
3. Assign an owner and reviewer.
4. Implement and test within 48 hours.
5. Commit the change in focused commits.
6. Tag the required commit as `crA` or `crB`.
7. Record what changed and line count in the report.

Do not invent the change requests before release.

## Final tags
```bash
git tag crA <commit>
git tag crB <commit>
git tag final <final-commit>
git push --tags
```
Only create CR tags after the corresponding real change request has been completed.
