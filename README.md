# BARG-CC Reliability Studio 4.1

A Streamlit-only interface for exploring document clustering and view-loss assurance. Based on the V4.0 local review package with SHA-256 7895255e8d949ffba5661492e1ebb83099e6ba6906c033f1157fab681c239d70. All seven original workspaces and the scientific engine are included. Results from the public Digits archive and experiments on imported documents are separate.

## Launch

Extract the ZIP. On Windows with Python 3.12 installed, run start_windows.bat, then open http://127.0.0.1:8501. Installation requires internet. Alternatively, in an activated Python 3.12 environment run

    python -m pip install -r requirements.txt
    python -m streamlit run streamlit_app.py --server.address 127.0.0.1

For Streamlit Community Cloud, place the contents of this folder in a separate GitHub repository or branch including .streamlit/config.toml, requirements.txt and packages.txt. Choose streamlit_app.py as the entry point with Python 3.12. Tesseract supports optional image OCR. The parser reads text from PDFs. Hosting limits and sleeping apps can affect response times.

Use trusted, non-sensitive documents only. The app processes uploads on the host. The parser does not sandbox arbitrary uploads. For public access, restrict access to trusted users or provide separate isolation. A session holds extracted text, cached features, assignments and audit results until cleared or the session ends. Save exports before clearing the session.

## First visit

1. Move the slider to compare the six recorded Digits experiments. The bars show overall certification. The affected metric uses only records that lost a view. A missing certificate leaves an assignment unresolved.
2. Choose Run 18-document demo. This imports the bundled ZIP and fits the default Research configuration. Resume replaces this shortcut once records exist. For other data, choose Cluster documents and expand Import your files and configure OCR.
3. In Customize view, Focus gives compact spacing and ten documents per page. Roomy gives comfortable spacing and 25. Both switch PCA to on demand. Neither changes the computation profile. Adjust the palette and other controls independently. Save preferences exports the same four settings as V4.0.
4. Open Advanced settings to change the gate, normalization, K range or seed. Pin a run and compare after rerunning on the same import. Explore K selection and elbow charts opens the original interactive charts and table. Use the PCA toggle to inspect projections and keywords.
5. Run the one-refit audit. If no records lost a view, affected coverage is undefined. Save run summary exports Markdown with aggregate results, excluding filenames, document text and identifiers. Use the existing reproducibility report and CSV downloads for details.
6. On a phone, open the sidebar from the upper left. If a preset changes layout, Reset view restores display defaults without erasing experiment results.

## Checks

Run each test in a fresh process from the extracted directory.

    python -m unittest discover -s tests -v
    python smoke_ui.py
    python verify_ui.py
    python check_light.py
    python verify_reuse.py

See validation/ for local results and validation/v40/ for historical logs. V4_0_README.md and V3_2_README.md document the previous releases. The original performance_results.json and VALIDATION.txt are historical. Use the included SHA256SUMS.txt to check extracted files before editing.

## Local performance observations

In separate sequential Linux AppTest processes with one BLAS thread, the default document screen opened with no scientific engine, pandas or Plotly Express imported by V4.1. The first fit rendered zero Plotly charts until requested. The original two interactive charts remain available. The stylesheet shrank from 8,486 to 3,436 bytes. The ZIP includes additional verification evidence and screenshots.

| Stage | V4.0 seconds | V4.1 seconds |
|---|---:|---:|
| Home | 2.489 | 2.336 |
| Open document workspace | 8.585 | 0.366 |
| Import demo | 0.377 | 3.260 |
| First Research fit and display | 5.109 | 12.746 |
| Cumulative through first result | 16.559 | 18.708 |
| Median of three subsequent reruns | 0.719 | 0.281 |

V4.1 shifts work to the first import and fit. In this run, cumulative time increased. The process peak through opening the document screen dropped from 210.5 to 82.2 MiB. The peak after all three reruns was 263.4 versus 247.4 MiB. These are high-water marks for the test process. Timing was variable, especially in the earlier profile40 and profile41 logs that involved different concurrent workloads. No inference about hosted latency, Windows or larger datasets follows from this small sample.

Run python profile_studio.py in the root of each release on Linux, in fresh processes with OPENBLAS_NUM_THREADS, OMP_NUM_THREADS and LOKY_MAX_CPU_COUNT set to 1. Logs serial_v4 and serial_v41 list action, elapsed seconds, peak RSS in KiB, tracked imports and Plotly chart count. AppTest excludes browser painting, server startup and dependency installation. Browser checks used local Chromium at widths of 1400 and 390 pixels. The screenshots are in validation/.
