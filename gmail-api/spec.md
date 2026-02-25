# Spec: Gmail Mailing List Analyzer

## 1. Overview
The **Gmail Mailing List Analyzer** is a tool designed to process a large volume of emails retrieved via a Gmail search query and provide aggregate insights. It is particularly useful for understanding the activity, topics, and trends within a mailing list or a specific set of communications.

## 2. Functional Requirements
### 2.1 Data Retrieval
- **Input:** A standard Gmail search query (e.g., `label:work-mailing-list`, `list:dev-announcements@example.com`).
- **Mechanism:** Use the Gmail API to fetch message headers and metadata for all matching emails.
- **Pagination:** Efficiently handle large result sets (potentially thousands of emails).

### 2.2 Core Analysis Modules
- **Temporal Analysis:** 
    - Volume of emails per year, month, and day of the week. 
    - **Heatmaps:** Distribution of emails by hour of day (to identify when the list is most active).
    - Identification of activity peaks and dormancy periods.
- **Content Language Detection:** 
    - Identify the primary language of each email body using libraries like `langdetect` or `google-cloud-translate` (optional).
    - Distribution of languages across the entire dataset.
- **Subject Tag Extraction:** 
    - Parse subject lines for common square-bracketed tags like `[CV]`, `[JOB]`, `[IMPORTANT]`, `[ANN]`.
    - Support for custom regex patterns to find specific jargon or project-specific tags.
- **Sender & Domain Analysis:** 
    - Top N most active contributors (the "Power Users").
    - **Domain-level analysis:** Identify if the list is dominated by specific organizations (e.g., @gmail.com vs @university.edu vs @company.com).
- **Network Analysis (Optional):**
    - Who starts the most threads vs. who replies the most.
    - Interaction matrix (who is replying to whom).

### 2.3 Advanced Insights (Optional/Future)
- **Topic Modeling:** Use basic NLP (TF-IDF or LDA) to extract key themes.
- **Sentiment Analysis:** General sentiment of the mailing list over time.
- **Attachment Analysis:** Types and sizes of files shared.

## 3. Technical Architecture
### 3.1 Stack
- **Language:** Python 3.x
- **APIs:** Google Gmail API (v1)
- **Data Processing:** `pandas`
- **NLP:** `langdetect` (for language), `re` (for tag extraction)
- **Visualization:** `matplotlib` or `plotly`

### 3.2 Workflow
1. **Authentication:** OAuth2 flow to access user's Gmail.
2. **Fetch:** Iteratively call `users.messages.list` and `users.messages.get`.
3. **Parse:** Extract `Date`, `Subject`, `From`, and `Snippet` (or body content).
4. **Transform:** Convert raw JSON to a structured `pandas` DataFrame.
5. **Analyze:** Run metrics across the DataFrame.
6. **Output:** Generate reports (Console, CSV, or HTML dashboard).

## 4. Output Format
- **CLI Summary:** A quick text-based overview in the terminal.
- **CSV Export:** Raw processed data for further analysis in Excel/Google Sheets.
- **Visual Reports:** Charts showing trends (emails per year) and distributions (languages, tags).

## 5. Security & Privacy
- **Scoping:** Request `gmail.readonly` scope only.
- **Local Processing:** All data analysis should be done locally; no sensitive email content should be sent to external servers.
