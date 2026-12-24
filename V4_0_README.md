# BARG-CC Reliability Studio 4.0
Streamlit-only research edition, local review build. Based on DebmalyaRay9989/BARG_CC_Streamlit_Studio_V3_2 at 770618b0541ec50ff2c8ec63d6b6b66b43fc5caa. The parent README, historical validation notes, research paper and evidence retain their original context. This build excludes the unrelated nested JOSS LaTeX ZIP. No change to the separately distributed bargcc Python package.

## Start
Extract all files first. On Windows with Python 3.12 installed, double-click start_windows.bat, then visit http://127.0.0.1:8501. The first installation requires internet. Alternatively use the following PowerShell commands from the extracted directory.

    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe -m streamlit run streamlit_app.py --server.address 127.0.0.1

For Community Cloud, use a separate GitHub branch or repository containing these extracted files, including .streamlit/config.toml. Select streamlit_app.py and Python 3.12. Keep the public demo limited to trusted, non-sensitive inputs. The original document parser is not a sandbox. Public untrusted upload processing would require additional isolation. Optional image OCR needs Tesseract on PATH, available through a packages.txt containing tesseract-ocr on Community Cloud. PDF extraction remains text only. Community Cloud may sleep or enforce resource limits. The limits in the parser are upper bounds, and hosting or Streamlit may impose lower limits.

## Try the changes
1. Move the Home slider to inspect actual archived Digits results. The affected group has no denominator at zero dropout. Use the fresh simulation button for a new experiment.
2. Choose a sidebar palette. Under Customize view choose spacing, PCA/keywords and page size. Save preferences downloads a JSON file with four settings only. Restore uses that file. Reset view leaves research results intact.
3. Click Cluster documents, load the mixed demo and run the matched baseline. Research remains the default. Pin this run and increase Maximum K to 5. Run again. Inspect fit reuse and partition agreement. The pin holds one result in the current session and is cleared on a new import. ARI compares partitions, not ground truth.
4. Open PCA and keywords on demand or choose Always show. Search all extracted text within the parser limits. Inspect a document, run the one-refit and seed sensitivity audits, and export results. Run time in V4 covers preparation and clustering, excluding optional PCA and keywords.
5. Visit all seven original workspaces via the sidebar. Workspace 01 defers the artifact browser. Workspace 06 separates new simulations from archived results. Workspace 07 verifies evidence. Clear session data releases app-held data. No persistent recovery of uploads is provided.

## Computation and limits
The optional in-memory fit cache is scoped to a single session. It holds at most 24 entries and 4 MiB of label/center arrays, excluding overhead. Its identity uses shape, dtype, ordered matrix bytes, K, seed and restarts. Silhouette fallback, baseline matching, ranking, audit calculations and thresholds remain in the original processing path. A cache hit returns independent arrays. Never use Quick results as full-budget Research results. Search results and preferences do not alter fitting. The memory estimate is only for pairwise matrices. Hosted startup, concurrent users and large archives require separate measurements.

## Validation
From the app directory in the installed environment, run each command without Python optimization flags.

    python -m unittest discover -s tests -v
    python smoke_ui.py
    python verify_ui.py
    python verify_reuse.py

See validation/ for captured local logs and the unmodified V3.2 reference engine. The dependency test now checks Streamlit 1.68.0, pinned for deferred download and expander functionality. Timings use the 18-record bundled demo and five paired engine measurements with prepared features. No cloud or Windows performance can be inferred. Historic performance_results.json refers to the earlier V3.2 package. See V3_2_README.md for the seven original workspaces, batch use and scientific assumptions.

Two local runs are included in first_comparison.txt and comparison.txt. Median times changed from 102 to 54 ms in the first run and from 343 to 1393 ms in the second (V3.2 to V4). Timings varied substantially. Reuse reduced fit counts, but an elapsed-time benefit has not been established. Measure on your target host before drawing conclusions.
