# ⚡ High-Performance AI App: Q&A Bot & Text Summarizer (Tasks 1 & 2 Complete)

## 🎯 Assignment Goal & Project Overview

[cite_start]This project successfully completes **two core tasks** of the "Intern Assignment: Build a Tiny AI-Powered App" and implements advanced features to **go beyond the minimum**:

1.  [cite_start]**AI Q&A Bot (Task 1):** A conversational chat interface with memory[cite: 11, 12].
2.  [cite_start]**Text Summarizer (Task 2):** A utility to process external documents and URLs, summarizing the content in 3 sentences.

The application is built for maximum performance and efficiency by leveraging **Groq's API** running on its high-speed LPU.

---

## 💻 Tech Stack

| Component | Technology | Purpose |
| :--- | :--- | :--- |
| **Frontend/UI** | [cite_start][Streamlit](https://streamlit.io/)  | Interactive web application framework. |
| **Backend/Inference** | [Groq API](https://groq.com/) | High-speed LLM inference. |
| **Data Extraction** | `pypdf`, `requests`, `BeautifulSoup` | [cite_start]Processing of local **PDF/TXT files** and **external web page URLs**. |
| **Models Used** | `llama-3.1-8b-instant`, `llama-3.3-70b-versatile` | Supported Groq models selected for speed and versatility. |
| **Language** | Python | [cite_start]Core programming language[cite: 6]. |

---

## 🚀 Quick Start (How to Run Locally)

### 1. Prerequisites

Ensure you have Python 3.9+ installed.

### 2. Get the Code & API Key

1.  Clone this repository:
    ```bash
    git clone [Your GitHub Repo URL]
    cd [your_repo_name]
    ```
2.  Get your **Groq API Key** from the Groq console.
3.  Set up the API key securely using **Streamlit Secrets**:
    * Create a folder named `.streamlit` in your project root directory.
    * Inside the `.streamlit` folder, create a file named `secrets.toml`.
    * Add your API key to the file:
        ```toml
        # .streamlit/secrets.toml
        GROQ_API_KEY="your_gsk_key_here"
        ```

### 3. Install Dependencies and Run

Install **all required Python libraries**, including those for PDF reading and web scraping:

```bash
pip install streamlit groq pypdf requests beautifulsoup4