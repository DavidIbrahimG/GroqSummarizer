# 🦜 LangChain Summarizer (YouTube & Websites)

This project is a **Streamlit web application** that allows users to
paste a YouTube URL or a website URL and receive a concise, faithful
summary of the content using **LangChain**, **Groq's LLMs**, and modern
document loaders.

The goal is to make it easy to **summarize long-form content (articles,
blogs, video transcripts, etc.) into clear summaries** that preserve key
details while reducing noise.

------------------------------------------------------------------------

## ✨ Features

-   🎥 **Summarize YouTube videos** (extracts transcripts when
    available).\
-   🌐 **Summarize website content** (supports plain HTML pages, blogs,
    and some SPAs via fallbacks).\
-   📝 **Adaptive summarization**:
    -   Short snippets → summarized into a few sentences.\
    -   Medium content → \~300-word summary.\
    -   Long documents → broken into chunks with `map_reduce`
        summarization.\
-   🔑 **Secure API key input** via Streamlit sidebar (no need to set
    env vars manually).\
-   🖥 **Preview extracted content** before summarization, so you know
    what the model is actually seeing.\
-   🦾 Built with **LangChain classic chains** (`load_summarize_chain`)
    for simplicity and stability.





    <img width="1465" height="874" alt="Screenshot 2025-10-23 at 18 47 20" src="https://github.com/user-attachments/assets/cddea81d-eca6-4b97-ae81-8f6bd22353c9" />


    <img width="1463" height="872" alt="Screenshot 2025-10-23 at 18 49 47" src="https://github.com/user-attachments/assets/fa79d649-825d-409e-a86c-2d01ebbae655" />

    


------------------------------------------------------------------------

## 🏗 Tech Stack

-   [Streamlit](https://streamlit.io/) --- frontend for the summarizer
    UI.\
-   [LangChain](https://www.langchain.com/) --- orchestration framework
    for chains and prompts.\
-   [Groq API](https://groq.com/) --- fast, cost-effective LLM
    inference.\
-   Document loaders:
    -   `YoutubeLoader` (for transcripts)
    -   `UnstructuredURLLoader` (for plain HTML)
    -   Fallback: `requests + BeautifulSoup` for websites.\
-   Optional: [Playwright](https://playwright.dev/) if you want to
    handle **JS-heavy SPAs**.

------------------------------------------------------------------------

## 📦 Installation

### 1. Clone the repo

``` bash
git clone https://github.com/yourusername/textsummarisation.git
cd textsummarisation
```

### 2. Create a virtual environment

``` bash
python3.11 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

``` bash
pip install -r requirements.txt
```

> **Note**: Works best with Python 3.11 or 3.12.\
> If you want Playwright support, also run:
>
> ``` bash
> playwright install chromium
> ```

------------------------------------------------------------------------

## 🔑 Configuration

-   Get a free [Groq API Key](https://console.groq.com/).\
-   You don't need to export it as an environment variable --- just
    paste it in the Streamlit sidebar when running the app.

------------------------------------------------------------------------

## 🚀 Usage

Run the app:

``` bash
streamlit run app.py
```

1.  Enter your **Groq API key** in the sidebar.\
2.  Paste a **YouTube URL** or a **website URL** into the input box.\
3.  Click **Summarize**.\
4.  Wait for:
    -   Content extraction (shows a preview of extracted text).\
    -   Summarization (adaptive based on text length).

------------------------------------------------------------------------

## 📂 Project Structure

    .
    ├── app.py              # Streamlit app
    ├── requirements.txt    # Dependencies
    └── README.md           # Project documentation

------------------------------------------------------------------------

## 🛠 How It Works

1.  **Document loading**
    -   YouTube transcripts via `YoutubeLoader`.\
    -   Websites via `UnstructuredURLLoader` (with headers).\
    -   Fallback to `requests + BeautifulSoup` if no text is found.
2.  **Adaptive summarization strategy**
    -   **Short (\<1k chars)** → 3--4 sentence summary (`stuff` chain
        with simple prompt).\
    -   **Medium (\<8k chars)** → \~300 words (`stuff` chain with
        extended prompt).\
    -   **Long (\>=8k chars)** → split into chunks and run `map_reduce`
        summarization.
3.  **LLM**
    -   Defaults to `llama-3.1-8b-instant` on Groq.\
    -   Can be swapped with `mixtral-8x7b-32768` or other supported Groq
        models.

------------------------------------------------------------------------

## 🔮 Future Improvements

-   ✅ Add full Playwright integration for JS-heavy SPAs.\
-   ✅ Allow exporting summaries as **PDF/Markdown**.\
-   ✅ Option to compare summaries across different models (e.g., Gemma
    vs Llama).\
-   ✅ Add caching layer for repeated URLs.

------------------------------------------------------------------------

## 🤝 Contributing

Contributions are welcome!\
Please open an issue or PR if you'd like to improve the summarization
logic, add loaders, or fix bugs.

------------------------------------------------------------------------

## 📜 License

This project is released under the MIT License.\
Feel free to fork and adapt.

------------------------------------------------------------------------

## 🙌 Acknowledgements

-   [LangChain](https://www.langchain.com/) for chain abstractions.\
-   [Groq](https://groq.com/) for blazing-fast LLM inference.\
-   [Streamlit](https://streamlit.io/) for the simple UI framework.
