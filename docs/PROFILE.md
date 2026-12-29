# Profile maintenance

The profile uses self-contained SVGs with SMIL animation. GitHub may show a
still image in clients that disable animation. The HTML preview uses the same
panels and project content as the README.

## Local generation

Use Python 3.10 or newer. No third-party Python packages are required.

```sh
python -m scripts.build
python -m unittest discover -s tests -v
python -m scripts.build --preview preview
```

Open `preview/index.html` locally. To retrieve a fresh snapshot, run
`python -m scripts.build --refresh --preview preview` with internet access.
The public calendar and REST endpoints do not require a token. Search API rate
limits apply. The build stops before replacing outputs if retrieval or SVG
validation fails.

For contribution type breakdowns, set `GITHUB_TOKEN` or `GH_TOKEN` in the
environment. Use a GitHub token with access to the public profile and
read-only repository metadata. A classic token with no additional scopes can
read public data. GitHub may require an appropriate repository permission for
fine-grained tokens. Do not commit tokens. A token with private access can
change the aggregate counts returned by GraphQL. Repository names and URLs
for private repositories are filtered out before persistence.

## Daily workflow

The scheduled workflow runs at 00:30 UTC and also supports manual dispatch.
Changes to the generators on the default branch also trigger a refresh.
It uses the Actions token by default. Optionally set the repository secret
`PROFILE_READ_TOKEN` to a read-only token if GitHub cannot return GraphQL
contribution details with the Actions token. The workflow requires
`contents: write` to update the dedicated `profile/live-data` branch.
It never pushes to `main`.

The README references dynamic images and the activity list on
`profile/live-data`. After the approved profile changes are published,
run the workflow once to initialize this branch. Scheduled runs use the
default branch and update the data branch. If the workflow fails, the last
successful data branch remains available. GitHub schedules can be delayed.
Branch protection must allow the Actions token to write the data branch.

## Data definitions

- Calendar counts come from GitHub's publicly visible contribution calendar,
  including any anonymous private contribution totals the account elects to
  display. No private repository names are stored.
- Streaks count consecutive days in the displayed window. The current streak
  allows an unfinished final day with zero contributions. The longest streak
  is bounded by the displayed window.
- Commit trends use GitHub's public commit search for the account over the
  displayed 91-day interval. Search covers default branches and differs from
  the contribution calendar. Results are paginated and incomplete searches
  stop generation. Seven-day bins use UTC commit dates.
- Repository totals include public forks. Stars and language counts exclude
  forks. Language bars count repositories by primary language.
- Recent events come from GitHub's public events endpoint, which has limited
  retention. The linked activity file contains public commit and event links.
- GraphQL contribution type totals are included when a token is available.
  Restricted counts are shown separately where GitHub provides them.

## Design credit

The portfolio panels, animated city and fish routing are adapted from
[github-profile-alive](https://github.com/Yadavbalbir/sudoengineer-resources/tree/main/github-profile/github-profile-alive)
by Yadavbalbir. The original project permits reuse of its code samples.
Space Grotesk and Inter are included under the SIL Open Font License in
`scripts/fonts/`. The technology icons are from Skill Icons.
The content, calendar and data pipeline are customized for this profile.
