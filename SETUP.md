# Install your GitHub profile

1. Extract this ZIP. Open your profile repository: https://github.com/AdeelAliYousaf/AdeelAliYousaf
2. Make a backup or commit of the existing profile README. If a differently capitalized README is already present (for example, ReadMe.md), replace or rename it rather than keeping two competing README files.
3. Copy README.md, assets/, scripts/ and .github/ into the repository root. Keep those folder names. Do not include this SETUP.md unless you want it in the repository.
4. Commit the changes to the default branch. The animated SVG panels are self-contained and require no external assets.
5. Open the repository's **Actions** tab. Select **Refresh engineering telemetry**, click **Run workflow**, and start the first run. The dashboard will display actual public GitHub data after a successful run; until then it shows a clearly marked placeholder.
6. If the workflow cannot push, check that repository or organization policy allows GitHub Actions to write repository contents. The workflow needs only contents: write and the default GITHUB_TOKEN. Never paste a private access token into the README.
7. Your profile will display at https://github.com/AdeelAliYousaf

The dashboard refreshes once a day and on manual runs. It uses GitHub's GraphQL API and does not rely on hosted statistics cards or paid APIs. Exact contribution visibility follows GitHub's access rules. SVG animation support can vary by client; the static panels remain readable.
