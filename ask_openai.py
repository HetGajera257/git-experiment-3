"""Send a prompt to the OpenAI API and print the reply.

Usage: OPENAI_API_KEY=... python3 ask_openai.py "Your question"
Set OPENAI_MODEL to use a different model.
"""

import json
import os
import sys
import urllib.error
import urllib.request

API_URL = "https://api.openai.com/v1/chat/completions"
DEFAULT_MODEL = "gpt-4o-mini"


def ask(prompt, api_key):
    body = json.dumps(
        {
            "model": os.environ.get("OPENAI_MODEL", DEFAULT_MODEL),
            "messages": [{"role": "user", "content": prompt}],
        }
    ).encode("utf-8")
    request = urllib.request.Request(
        API_URL,
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        reply = json.load(response)
    return reply["choices"][0]["message"]["content"]


def main():
    if len(sys.argv) != 2:
        sys.exit('Usage: python3 ask_openai.py "Your question"')
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        sys.exit("Set the OPENAI_API_KEY environment variable first.")
    try:
        print(ask(sys.argv[1], api_key))
    except urllib.error.HTTPError as error:
        sys.exit(f"OpenAI API returned an error: {error.code} {error.reason}")
    except urllib.error.URLError as error:
        sys.exit(f"Could not reach the OpenAI API: {error.reason}")


if __name__ == "__main__":
    main()
