# VAC-Lab RC1 and submission-candidate replication archive

Public repository: https://github.com/waildeshouxinxiang-design/VAC-Lab-Replication

From this extracted directory, run one command:

    python reproduce_offline.py

Requires Python 3.11 or later and Tectonic with its LaTeX bundle cached or installed locally. The runner uses Tectonic's --only-cached mode and does not call model APIs. It verifies the SHA-256 inventory, replays 3,408 saved Actor branches through both evaluators, reconstructs the six-task G3 paired bootstrap and 60-row semantic audit, regenerates seven vector figure pairs and eleven RC1 TeX tables, derives the preserved RC1 TeX source, and compiles its PDF using the frozen RC1 bibliography. It also regenerates the new submission figures and tables and compiles the v1.0 submission-candidate PDF using the completed bibliography. Outputs are written under audit. All source, data, stimuli, and both bibliography versions are included. The separate EMSE_SUBMISSION_SOURCE.zip is a flat LaTeX upload archive. A new live model run is a distinct experiment and can differ because provider models and routing may drift.

## Platform note on code sandbox replay

Candidate Python code (C01-C06 and L2C01-L3C06) was originally evaluated on Windows 11 using native AppContainer zero-capability tokens and suspended Job Objects (vaclab/windows_sandbox.py). The offline runner replays saved actions and recomputes check outcomes without model API calls. On Linux and macOS, candidate-code execution falls back to a timed subprocess without Windows AppContainer kernel confinement. Cross-platform reproduction has not been independently validated for this release.

## License

Original source code, tests, and runtime configuration are licensed under the MIT License (LICENSE-CODE). Original research data, stimuli, metrics, manuscript, tables, figures, and documentation are licensed under Creative Commons Attribution 4.0 International (CC BY 4.0; LICENSE-DATA). The ZIP archives contain both kinds of material; each file follows its category. Third-party material retains any separate license or notice.
