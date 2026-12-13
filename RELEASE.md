# RP Prefix release process

1. Update the version/interface in `RPPrefix.toc` and the release notes in `CHANGELOG.md`. Push a branch or open a pull request. The workflow packages with BigWigs `-d` (no uploads to CurseForge) and attaches a verified ZIP to the GitHub Actions run. You can also run the workflow manually to get a preview.
2. Install the preview ZIP in a test WoW client and verify the prefix and toggle work before merging. Do not tag an untested build.
3. Before the first release, configure the GitHub Actions environment `curseforge-release`: store `CF_API_TOKEN` as an environment secret, restrict deployments to the version-tag pattern `v[0-9]+.[0-9]+`, and use required reviewers if available. Restrict creation of version tags through a GitHub ruleset if available. Do not add a repository-wide publishing token.
4. After the changes are on `main` and you intend to publish, push a single version tag (for example, `v1.07`) pointing at the tested commit on `main`. The tag must match the TOC version exactly. The workflow validates the tag and ZIP before the environment-protected job can upload to CurseForge project 308457. A branch push, PR, or manual dispatch never publishes.
5. Check the CurseForge file ID in the workflow log and confirm the file and game version on CurseForge. Do not rerun an upload that already returned a file ID.

The ZIP contains only the `RPPrefix/` add-on directory with its TOC, both Lua files, and the license.