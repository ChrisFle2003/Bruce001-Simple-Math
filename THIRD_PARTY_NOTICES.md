# Third-Party Notices

Project: BRUCE / bruce-core  
Version: 0.1.0  
Maintainer / Copyright holder: Christopher Flegel  
Status: Proprietary / confidential project unless separately licensed in writing.

## Purpose

This document records third-party software, libraries, tools, frameworks, generated materials, and license-relevant components known to be used by this repository at the time of review.

It is intended to support future commercial licensing, internal audits, customer due diligence, and clean handover of BRUCE as a proprietary software project.

## Summary

At the time of this notice, BRUCE does not declare any runtime third-party Python package dependencies.

The current `pyproject.toml` declares:

```toml
dependencies = []
```

The current Python source imports only Python standard-library modules, including but not limited to:

- `argparse`
- `dataclasses`
- `datetime`
- `json`
- `pathlib`
- `re`
- `sys`
- `typing`
- `unittest`
- `tempfile`
- `shutil`
- `subprocess`

Python standard-library modules are distributed as part of Python and are not separate third-party package dependencies of this project.

## Runtime third-party dependencies

None currently declared.

## Build-system dependency

The repository declares the following build-system requirement:

```toml
[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.build_meta"
```

### setuptools

- Component: `setuptools`
- Usage: Python packaging/build backend
- Scope: Build-time / packaging support
- Declared version: `setuptools>=68`
- License: Setuptools is commonly distributed under the MIT License, but the exact license text and version should be verified from the installed package or official upstream metadata before commercial delivery.
- Notice action required before release: Include the exact `setuptools` license text if BRUCE is distributed with, bundles, vendors, or otherwise ships setuptools or parts of setuptools.

If BRUCE is distributed only as source code or an internal project that requires customers to install build tools separately, confirm with legal counsel whether separate redistribution notices are required.

## Python interpreter

BRUCE requires Python:

```toml
requires-python = ">=3.11"
```

Python itself is not bundled in this repository unless separately packaged by the distributor.

If BRUCE is later shipped together with a Python runtime, Docker image, executable bundle, installer, virtual environment, or appliance image, the distributor must include the applicable Python license and notices for the exact Python version shipped.

## AI-assisted development notice

BRUCE has been developed with assistance from AI tools, including OpenAI ChatGPT and/or Codex, under the direction of Christopher Flegel.

This notice does not grant any rights to OpenAI services, models, trademarks, APIs, accounts, prompts, or non-public OpenAI materials. BRUCE must not be marketed as an official OpenAI product, OpenAI partnership, or OpenAI-certified technology unless such permission is separately granted in writing.

Recommended companion document:

```text
AI_PROVENANCE.md
```

The AI provenance document should describe how AI assistance was used, who selected and reviewed the generated material, and which parts of the architecture, integration, testing, and commercial direction were authored or controlled by Christopher Flegel.

## Project-owned materials

Unless otherwise stated in a separate written agreement, the following materials are intended to be treated as project-owned BRUCE materials:

- BRUCE architecture and concept documents
- BRUCE source code under `bruce/`
- BRUCE module definitions under `modules/`
- BRUCE tests under `tests/`
- BRUCE documentation under `docs/`
- BRUCE examples and trace models
- BRUCE naming, roadmap, release notes, and internal specifications

Before licensing or sale, confirm that all contributors, contractors, employers, schools, companies, or third parties have no conflicting rights in the project.

## Generated files and local artifacts

The repository may contain generated or local development artifacts such as:

- `__pycache__/`
- `*.pyc`
- temporary trace files
- local logs
- local environment files

These files should normally not be distributed as part of a commercial source release unless there is a specific reason to include them.

Recommended release hygiene:

```text
Remove __pycache__/ and *.pyc before delivery.
Ensure .gitignore excludes generated caches and local-only files.
Review traces for confidential, personal, customer, or machine-specific data.
```

## Future dependency tracking

If new dependencies are added later, this file must be updated before any commercial delivery, license grant, pilot, due diligence review, or source-code handover.

For every new dependency, record at minimum:

```text
Component:
Version:
Website / upstream source:
License:
Usage in BRUCE:
Runtime, build-time, development-only, or optional:
Bundled with BRUCE? yes/no:
Modifications made? yes/no:
Required notice or attribution:
Commercial-use concerns:
```

## Recommended pre-release checklist

Before BRUCE is licensed, sold, delivered to a company, or used in a paid pilot, perform the following checks:

- [ ] Confirm `pyproject.toml` dependency list is current.
- [ ] Run an import/dependency scan over the repository.
- [ ] Check for vendored third-party code copied into the repository.
- [ ] Check for copied snippets from external websites, Stack Overflow, GitHub, documentation, or examples.
- [ ] Check for images, icons, fonts, PDFs, datasets, or templates that may require attribution or licensing.
- [ ] Remove generated caches such as `__pycache__/` and `*.pyc`.
- [ ] Remove secrets, API keys, tokens, local usernames, absolute machine paths, and customer data.
- [ ] Add or review `LICENSE`.
- [ ] Add or review `AI_PROVENANCE.md`.
- [ ] Add or review `CONFIDENTIALITY.md` or NDA handling notes.
- [ ] Confirm whether Python, setuptools, or other tools are bundled in the delivery package.
- [ ] If Docker, installers, binaries, or appliances are created, audit the full image/package contents separately.
- [ ] Have legal counsel review the final commercial license, liability terms, warranty disclaimers, and IP ownership clauses.

## Current notice status

This file is based on the repository state reviewed at the time of creation. It is not a legal opinion and does not replace a professional legal review.

Current known third-party runtime dependencies: none declared.  
Current known build-system dependency: setuptools.  
Current known required external runtime: Python >= 3.11.

