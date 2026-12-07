# Contributing to awesome-sre-tools

Anyone can contribute to this list, just make sure you follow the below guidelines.
This guide may evolve from time to time, please make sure you adhere to these guidelines whenever you create a PR.

- No duplicate entries.
- Add your listing at the bottom of each section.
- Make sure there are no dead url's in your submission.
- If required, propose a new section and add it to the Table of contents
- Provide proper commit messages and mention what exactly you are doing in your PR (No marketing lingo, just the actual context)
- If there is a merge conflict, please rebase and resolve the conflicts and then submit the PR again.

## Offline duplicate check

The pull-request check compares the README against the contribution's base. It
flags increases in repeated primary HTTP(S) links in list bullets and accepts
unchanged legacy duplicates. It does not fetch URLs or guarantee reachability,
and ignores secondary links, reference links and fenced examples. To run it
locally after fetching your base branch:

```sh
baseline="$(mktemp)"
trap 'rm -f "$baseline"' EXIT
git show origin/master:README.md > "$baseline"
python3 scripts/list_lint.py "$baseline" README.md
```
