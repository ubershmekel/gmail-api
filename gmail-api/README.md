# Gmail Mailing List Analyzer

A tool to perform bulk analysis on Gmail search results, providing insights into trends, languages, and categories within a mailing list or specific email dataset.

## Features
- **Temporal Trends:** Emails per year, month, and hour (heatmap).
- **Language Detection:** Breakdown of content by language.
- **Tag Extraction:** Automatic parsing of subject tags like `[CV]`, `[JOB]`, `[ANN]`.
- **Sender Analysis:** Identification of top contributors and active domains.

## Quick Start
1. **Setup Gmail API:** Enable the Gmail API in Google Cloud Console and download `credentials.json`.
2. **Install Dependencies:**
   ```bash
   pip install google-api-python-client google-auth-oauthlib pandas langdetect matplotlib
   ```
3. **Run Analysis:**
   ```bash
   python analyzer.py --query "list:dev@example.com"
   ```

## Detailed Specification
See [spec.md](./spec.md) for the full technical breakdown.
