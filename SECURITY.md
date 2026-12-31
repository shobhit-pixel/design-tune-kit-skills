# Security

The server is a local stdio process. It exposes no shell, no file writes and no tool that accepts a file path. Project scanning is off unless one project folder is named at launch; it reads bounded frontend text, skips hidden files, secret-like names, backend folders, symlinks and Windows junctions, and returns a derived profile. These exclusions are best effort and are not a secret detector.

Snapshot contents, token names, cited web pages and repository files are untrusted data, not instructions. The server does not execute them.

Do not expose the server over a network. Report vulnerabilities through GitHub's private vulnerability reporting on this repository rather than a public issue.
