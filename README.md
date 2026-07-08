# RHOAI Mistral Sample

This sample calls `mistral-small-3-1-24b-instruct-fp8` deployed on Red Hat OpenShift AI through an OpenAI-compatible endpoint, such as vLLM.

## Setup

```bash
cd openai-sdk-sample
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Set your RHOAI model endpoint:

```bash
cp .env.example .env
```

Then edit `.env`:

```env
MODEL_URL=https://<your-rhoai-model-route>/v1
MODEL_TOKEN=<your-token-if-required>
MODEL_NAME=mistral-small-3-1-24b-instruct-fp8
```

If your endpoint does not require authentication, set `MODEL_TOKEN=dummy`.

For a MaaS gateway protected by Kuadrant/AuthPolicy, use a Kubernetes service account
token with the gateway audience:

```bash
oc create token user1-b3daa77b \
  -n maas-default-gateway-tier-premium \
  --audience=maas-default-gateway-sa
```

Put the generated token in `MODEL_TOKEN`.

## Run

```bash
python app.py
```

Send your own prompt:

```bash
python app.py "Explain when Mistral Small 3.1 is a good model choice."
```

Use streaming:

```bash
python app.py --stream "List three advantages of deploying LLMs on RHOAI."
```

Limit generated completion tokens:

```bash
python app.py --max-tokens 10 "Explain Mistral Small 3.1."
python app.py --stream --max-tokens 10 "Explain Mistral Small 3.1."
```

`max_tokens` limits generated output tokens, not characters, words, or the total prompt plus response length.

## Endpoint Format

Use the base `/v1` URL for `MODEL_URL`.

For example:

```bash
export MODEL_URL="https://mistral-small-example.apps.example.com/v1"
```

The OpenAI SDK will call:

```text
POST /chat/completions
```
