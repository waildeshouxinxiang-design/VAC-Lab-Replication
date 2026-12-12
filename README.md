# VAC-Lab RC1 and submission-candidate replication archive

Public repository: https://github.com/waildeshouxinxiang-design/VAC-Lab-Replication

From this extracted directory, run one command:

    python reproduce_offline.py

Requires Python 3.11 or later. The full Windows reproduction additionally requires Tectonic with its LaTeX bundle cached or installed locally; Tectonic runs in --only-cached mode. Neither path calls model APIs. On Windows, the runner verifies the SHA-256 inventory, replays 3,408 saved Actor branches through both evaluators, reconstructs the six-task G3 paired bootstrap and 60-row semantic audit, regenerates seven vector figure pairs and eleven RC1 TeX tables, derives the preserved RC1 TeX source, and compiles its PDF using the frozen RC1 bibliography. It also regenerates the new submission figures and tables and compiles the v1.0 submission-candidate PDF using the completed bibliography. Outputs are written under audit. All source, data, stimuli, and both bibliography versions are included. The separate EMSE_SUBMISSION_SOURCE.zip is a flat LaTeX upload archive. A new live model run is a distinct experiment and can differ because provider models and routing may drift.

## Platform note on code sandbox replay

Candidate Python code (C01-C06 and L2C01-L3C06) was originally evaluated on Windows 11 using native AppContainer zero-capability tokens and suspended Job Objects (vaclab/windows_sandbox.py). On Linux and macOS, python reproduce_offline.py uses the saved check vectors for deterministic trajectory and metric reanalysis without executing model-generated code. Do not invoke raw candidate-code re-execution on those hosts without an OS-level sandbox or container. The non-Windows path does not reproduce the Windows evaluator replay or PDF build.

## License scope

Original VAC-Lab source code, evaluators, and analysis scripts are MIT-licensed. Experimental task specifications, stimuli, and summary tables/metrics are CC-BY-4.0-licensed. Raw third-party API model responses in raw_data/runs/ are released for academic reproducibility subject to the respective model providers' terms of use. Manuscript files in manuscript/ remain under the author's copyright for journal publication. See LICENSE for boundaries.

Author: Lei Wan (Department of Information Science, Nanchang University College of Science and Technology, Jiujiang, Jiangxi, China; 3946482335@qq.com).
