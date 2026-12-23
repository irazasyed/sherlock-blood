# Security Policy

## Project status

Sherlock Blood is an **experimental** port built on Blood `0.0.20`, whose TLS and
cryptography packages are pre-alpha and unaudited. Do not treat this project as
production security software.

## Reporting a vulnerability

Please do not open public issues for sensitive vulnerabilities. Use GitHub's private
vulnerability reporting / Security Advisories for this repository once published, or
contact the repository maintainers directly with:

- affected version/commit
- a minimal reproduction
- impact assessment
- suggested fix, if known

This project primarily orchestrates HTTP probes and writes local reports; secrets such
as proxy credentials could appear in logs or command lines, so redact them in reports.
Note that upstream Blood toolchain vulnerabilities should be reported to the Blood
project as well.
