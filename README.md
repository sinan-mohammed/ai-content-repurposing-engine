# AI Content Repurposing Engine

AI Content Repurposing Engine is a modular Python system that converts long-form blog content into platform-specific outputs automatically.

It accepts:
- Blog URL
- Raw blog text

It generates:
- LinkedIn Post (150-300 words)
- Twitter/X Thread (5-10 tweets)
- YouTube Script (hook, explanation, CTA)
- Newsletter Summary (headings + bullets)

## System Architecture

```text
User Input (URL or text)
        |
        v
Content Parser
        |
        v
Semantic Analyzer
        |
        v
Content Planning Agent
        |
        v
Platform Generation Agents
  - LinkedIn Generator
  - Twitter Generator
  - YouTube Generator
  - Newsletter Generator
        |
        v
Quality Reviewer Agent
        |
        v
Final Output Display (CLI / Streamlit)
```

## Project Structure

```text
ai-content-repurposing-engine/
|- app/
|  |- main.py
|  `- streamlit_app.py
|- modules/
|  |- parser.py
|  |- semantic_analyzer.py
|  |- planner_agent.py
|  |- linkedin_generator.py
|  |- twitter_generator.py
|  |- youtube_generator.py
|  |- newsletter_generator.py
|  `- quality_reviewer.py
|- utils/
|  |- prompts.py
|  `- helpers.py
|- outputs/
|- requirements.txt
`- README.md
```

## Setup Instructions

1. Clone or open the project folder.
2. Create and activate a virtual environment.
3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Set environment variables (Groq only):

```bash
export GROQ_API_KEY="your_groq_key"
export LLM_MODEL="qwen/qwen3-32b"
```

## Run the App

### Streamlit UI

```bash
streamlit run app/streamlit_app.py
```

### CLI

Using URL:

```bash
python app/main.py --url "https://example.com/blog-post" --platforms linkedin twitter youtube newsletter
```

Using raw text:

```bash
python app/main.py --text "Your long-form blog text here..."
```

Output is saved to `outputs/latest_output.json` by default.

## Example Outputs

### LinkedIn Post (example excerpt)
```text
Most teams don't fail from lack of ideas. They fail from fragmented execution.
...
What would change in your workflow if every insight became a reusable content asset?
```

### Twitter Thread (example excerpt)
```text
1/ Most creators underuse their long-form content.
2/ One blog can become a week of channel-ready assets.
...
```

### YouTube Script (example excerpt)
```text
Hook:
What if one article could power your entire weekly content calendar?
...
```

### Newsletter Summary (example excerpt)
```text
Title: Repurposing Long-Form Content at Scale
TL;DR: Convert one deep article into multiple platform-native assets...
```

## Notes

- URL parsing uses `newspaper3k` with a BeautifulSoup fallback parser.
- Semantic analysis uses `SentenceTransformers` embeddings (`all-MiniLM-L6-v2`).
- LLM outputs are planned and generated with LangChain-based Groq chat model wrappers.
- Final content is post-processed by a quality review agent for readability and consistency.
