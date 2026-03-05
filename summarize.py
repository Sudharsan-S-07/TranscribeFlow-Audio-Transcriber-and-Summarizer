from transformers import pipeline
summarizer = pipeline("summarization", model="t5-small")

def summarize_text(text):
    summary = summarizer(text, max_length=60, min_length=25, do_sample=False)
    return summary[0]["summary_text"]
