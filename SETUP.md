# Installation

1. Create a public repository named AlbertoAlmeida77 with default branch main.
2. Copy the contents of this directory, including .github, into its root and commit.
3. Open Actions > Refresh profile > Run workflow. The scheduled refresh runs daily at 04:23 UTC.
4. If the workflow is blocked, inspect its logs and repository Actions settings. Refresh requests only contents:write on its own repository; validation uses contents:read. No personal access token is stored or needed by design. The live GraphQL access under the repository token must be verified on the first run.
5. If the repository default branch is not main, adjust refresh.yml accordingly.
6. Generated SVGs initially show an explicit pending message, rather than fabricated activity.
7. Contribution totals reflect GitHub visibility settings, including any anonymous private activity the user chooses to display. Project links are restricted to confirmed public repositories. Private repositories are not published.

Local validation: python3 scripts/validate.py
