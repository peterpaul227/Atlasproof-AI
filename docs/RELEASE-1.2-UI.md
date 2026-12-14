# v1.2 UI release

- Redesigned local and public interfaces: compact navigation, evidence pipeline, clear three-stage hierarchy, responsive score cards, scenario statuses, receipt verification, visible keyboard focus and reduced-motion support. No third-party UI dependencies.
- Fixed public unsafe control fetch: unsafe-demo.json rather than nonexistent unsafe.json. Zero failures now displays green, nonzero failures red.
- Engine version remains 1.1.0 (unchanged report protocol).
- 43/43 Python tests passed; both offline Chromium bridge suites passed. See test-results-ui.txt, browser-tests-v1.2.txt and public-demo-tests-v1.2.txt. Screenshots intro.png, dashboard.png and public-mobile.png show actual rendered UI.
- The public bridge used Python SHA-256 in lieu of native secure-context WebCrypto. Native browser navigation/download, hosted HTTPS, macOS, live providers, repository creation, hosting and submission are not verified. The included narrated video still shows v1.0 and should be updated before submission. No accessibility certification or comparative claim of best-in-class design.
