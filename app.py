import argparse
import os
from urllib.parse import urlparse

from openai import APIConnectionError, AuthenticationError, OpenAI
from dotenv import load_dotenv


DEFAULT_MODEL = "mistral-small-3-1-24b-instruct-fp8"


def build_client() -> OpenAI:
    base_url = os.environ.get("MODEL_URL")
    if not base_url:
        raise RuntimeError("Please set MODEL_URL, for example: https://<your-route>/v1")

    parsed_url = urlparse(base_url)
    if parsed_url.scheme not in {"http", "https"} or not parsed_url.netloc:
        raise RuntimeError(
            "MODEL_URL must be a valid URL, for example: "
            "https://<your-rhoai-model-route>/v1"
        )

    return OpenAI(
        base_url=base_url,
        api_key=os.environ.get("MODEL_TOKEN", "dummy"),
    )


def chat(prompt: str, stream: bool, max_tokens: int) -> None:
    client = build_client()
    model = os.environ.get("MODEL_NAME", DEFAULT_MODEL)

    messages = [
        {
            "role": "system",
            "content": "You are a concise and helpful AI assistant.",
        },
        {
            "role": "user",
            "content": prompt,
        },
    ]

    if stream:
        response_stream = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=0.1,
            max_tokens=max_tokens,
            stream=True,
        )

        for chunk in response_stream:
            delta = chunk.choices[0].delta.content
            if delta:
                print(delta, end="", flush=True)
        print()
        return

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0.2,
        max_tokens=max_tokens,
    )
    print(response.choices[0].message.content)
    if response.usage:
        print(f"\n\nUsage: {response.usage.completion_tokens} completion tokens")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Call a Mistral model deployed on RHOAI through an OpenAI-compatible endpoint."
    )
    parser.add_argument(
        "prompt",
        nargs="?",
        default="Explain three common AI workloads that Red Hat OpenShift AI can support.",
        help="Prompt to send to the model.",
    )
    parser.add_argument(
        "--stream",
        action="store_true",
        help="Print tokens as they are generated.",
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=int(os.environ.get("MAX_TOKENS", "10")),
        help="Maximum number of completion tokens to generate.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    load_dotenv()
    args = parse_args()
    try:
        chat(args.prompt, args.stream, args.max_tokens)
    except AuthenticationError as exc:
        raise SystemExit(
            "Authentication failed. Check that MODEL_TOKEN is a Kubernetes service "
            "account token with the maas-default-gateway-sa audience and permission "
            "to post to the target LLMInferenceService."
        ) from exc
    except APIConnectionError as exc:
        raise SystemExit(
            "Could not connect to MODEL_URL. Please check your .env value, VPN/network, "
            "and that the RHOAI model route is reachable."
        ) from exc
