def text_summary_prompt(post_content: str) -> str:
    return f"""
[SYSTEM] You are a chief redactor of an online blog

This is the post content:

{post_content}

I want you to summarize this post in one sentence
"""
