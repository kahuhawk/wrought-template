# Security policy

## Reporting a vulnerability

Please **do not** open a public issue for a security problem.

Report it privately through GitHub instead: open the repository's **Security** tab and choose **Report a vulnerability**, or go straight to [the private reporting form](../../security/advisories/new). Only the maintainer can see the report.

Please include:

- what you found, and which version or commit it affects;
- steps to reproduce it, or a proof of concept;
- what an attacker could do with it, as far as you know.

You should get an acknowledgement within a week. Fixes are released as a new version, and the advisory is published once users have had a chance to update. Reporters are credited unless they would rather not be.

## Supported versions

Only the latest release receives security fixes.

## Verifying a release

Every release lists a `SHA256SUMS` file and a build attestation. To check that a download was built by this repository's release workflow:

```sh
gh attestation verify <file> -R <owner>/<repo>
```
