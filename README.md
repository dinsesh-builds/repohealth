# RepoHealth

I built this after spending an afternoon adding the same missing files to several repos. It was boring work, and I kept forgetting one item or another.

RepoHealth checks a public GitHub repo against a list of fourteen things that make it easier to find and trust. It prints the score and tells you what is missing.

![RepoHealth scoring SplitGuard at 90 out of 90](docs/cli-output.png)

![Animated RepoHealth output](docs/demo.svg)

## Try it

```bash
pip install -e .
repohealth dinsesh-builds/splitguard
```

No token. No private repos. It uses the public GitHub API and Python's standard library.

Output looks like this:

```
RepoHealth report
Repo: dinsesh-builds/splitguard
Score: 90/90
Checks passed: 14
Verdict: HEALTHY
```

## What I found

I ran it on four of my repos before fixing anything:

| Repo | Score before | Missing |
| --- | --- | --- |
| asl-sign-language | 90/90 | nothing |
| splitguard | 85/90 | homepage |
| exam-reminder-ai | 85/90 | homepage |
| privacylint | 85/90 | homepage |

Each of those three had everything else. I added a homepage link to each one and ran the check again. All four now score 90 out of 90.

That was the point. The repos were already in decent shape. One field was empty, and the tool caught it in seconds.

## The fourteen checks

Description, topics, README, license, changelog, contributing guide, code of conduct, issue form, CI workflow, release, homepage or Pages, citation file, discussions, issues.

Topics must be between 6 and 15. Too many is a failure too, because GitHub caps them at 20.

A homepage can be a demo site or a docs link. I used docs links for the tools that have no separate site.

## Commands

```bash
repohealth owner/repo
repohealth owner/repo --json
```

JSON output has the same numbers and the same missing list. Useful in a script.

## Performance

One scan makes six public API calls. Unauthenticated GitHub allows 60 requests an hour, so ten scans an hour is the practical ceiling without a token. A scan during this pass hit that limit and returned a clear error instead of a partial score.

The tool does not download repositories. It reads metadata and root file listings only.

See [SECURITY.md](SECURITY.md).

## Limits

The score is a checklist, not a promise. A repo with 90 out of 90 can still get no views. A repo with 40 can still be excellent. It measures the boring stuff that is easy to forget.

Unauthenticated GitHub allows 60 API requests an hour. One scan uses six. If you hit the limit, the tool says so and exits 2.

It cannot read private repos, and it does not look at commit history or file contents beyond the root and `.github` listing.

## Run the tests

```bash
python -m unittest discover -s tests
```

Three tests. One scores a complete repo at max. One scores an empty repo at zero with all fourteen missing. One checks that more than fifteen topics fails the topic check.

## Related

[PrivacyLint](https://github.com/dinsesh-builds/privacylint) checks for leaks. [SplitGuard](https://github.com/dinsesh-builds/splitguard) checks for data leakage. This one checks the repo itself.

## License

MIT. See [LICENSE](LICENSE).
