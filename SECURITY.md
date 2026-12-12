# Security and privacy

Report suspected vulnerabilities through GitHub's private vulnerability reporting feature when available. If it is unavailable, open a public issue requesting a private contact channel, without exploit details or sensitive data. Include affected versions and a minimal synthetic reproduction privately.

The local ledger stores dates, labels, request keys, ticket IDs and charges in plaintext SQLite. Use restrictive directory permissions. Keep credentials, prompts and personal identifiers out of labels and keys. HTML exports include labels and aggregate spending. Do not commit them or publish them to a public web server.

Anyone who can modify the ledger or application can change or bypass enforcement. Use only trusted local files. Each deployment should retain provider-side account controls. For a suspected key leak, revoke that key at its provider and inspect actual usage.
