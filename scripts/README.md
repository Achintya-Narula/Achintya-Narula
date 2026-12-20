# How the observatory works

The profile uses self-contained SVGs. The scheduled job runs at minute 17 every six hours. It publishes changed drawings on the default branch only. A push that changes the scripts, sketchbook or workflow runs the checks on that branch too.

## Reproduce the drawings

Use Python 3.12 from the repository root. No third-party packages are required.

```sh
python -m unittest discover -s scripts
python scripts/generate.py --fake
```

The sample header and activity panel carry a preview label. They go to the ignored `preview/` directory. Running without a token has the same effect. For real data, supply `GITHUB_TOKEN` through the environment and run `python scripts/generate.py --require-live`. An API error stops the build before it writes the drawings.

## Read the instruments

- The header groups public commit contributions into 52 seven-day intervals ending on the current profile day in India. The peak label gives the first day of the busiest interval. The most recent interval wins a tie. A Gaussian filter rounds the copper orbit, and the reticle marks the raw maximum.
- The map covers 365 days arranged in Sunday-first weeks. It counts public commit, repository creation, issue, pull request and review contributions. A streak counts consecutive active days through today. An empty day ends the streak. GitHub's full calendar can include other activity, including anonymized private activity.
- The language gauge uses the top five languages by byte count across public repositories I own, excluding forks. The denominator includes all languages. Stars and repository counts use that same set. The gauge describes public code, not proficiency.
- The activity list uses recent public pushes and pull request activity in those repositories. When the public feed is empty, it shows my recent commits in the profile repository. A date beside each item keeps the display meaningful between refreshes.
- The timestamp is the UTC snapshot date. The [closed tour](../sketchbook/README.md) also changes on a UTC schedule. The engineering metrics come from [project notes](../notes/) and are independent of GitHub activity.

[Return to the profile](../README.md)
