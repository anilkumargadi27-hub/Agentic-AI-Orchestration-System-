import json
import math
import os
import re
from collections import Counter
from pathlib import Path

import httpx

docs = [
    line.split("|") for line in Path("knowledge/manual.txt").read_text().splitlines()
]


def terms(s):
    return Counter(re.findall(r"[a-z]{3,}", s.lower())) - Counter(
        {
            k: 100
            for k in [
                "the",
                "and",
                "for",
                "how",
                "should",
                "this",
                "what",
                "when",
                "can",
            ]
        }
    )


def cosine(a, b):
    return sum(v * b.get(k, 0) for k, v in a.items()) / max(
        1e-9, math.hypot(*a.values()) * math.hypot(*b.values())
    )


def retrieve(q):
    query = terms(q)

    def score(d):
        return cosine(query, terms(d[1] + " " + d[1] + " " + d[2]))

    return [d for d in sorted(docs, key=score, reverse=True) if score(d) > 0.09][:3]


# Opt-in enhancement. The policy engine retains exclusive control of the action.
key = os.getenv("NVIDIA_API_KEY")
model = os.getenv("NEMOTRON_MODEL")
embed = os.getenv("EMBED_MODEL")


async def advise(case):
    async with httpx.AsyncClient(
        base_url="https://integrate.api.nvidia.com/v1/",
        headers={"Authorization": f"Bearer {key}"},
        timeout=6,
        transport=httpx.AsyncHTTPTransport(retries=1),
    ) as client:

        async def call(path, **data):
            return (await client.post(path, json=data)).raise_for_status().json()

        result = {}
        if embed:

            async def vectors(items, kind):
                r = await call(
                    "embeddings",
                    model=embed,
                    input=items,
                    input_type=kind,
                    encoding_format="float",
                )
                return [
                    dict(enumerate(x["embedding"]))
                    for x in sorted(r["data"], key=lambda i: i["index"])
                ]

            passages = await vectors([" ".join(d[1:]) for d in docs], "passage")
            query = (await vectors([case["mode"]], "query"))[0]
            matches = [
                (cosine(query, v), d)
                for v, d in zip(passages, docs, strict=True)
                if len(query) == len(v)
            ]
            result["semantic"] = [
                d for s, d in sorted(matches, reverse=True) if s > 0.5
            ][:2]
        if model:
            payload = {
                k: case[k] for k in ("mode", "evidence", "action", "sources", "risk")
            }
            r = await call(
                "chat/completions",
                model=model,
                max_tokens=512,
                messages=[
                    {
                        "role": "user",
                        "content": "Review this simulation only. Human approval required. Return JSON with action copied exactly and a short explanation. "
                        + json.dumps(payload | result),
                    }
                ],
            )
            response = json.loads(r["choices"][0]["message"]["content"])
            if response["action"] != case["action"] or not isinstance(
                response["explanation"], str
            ):
                raise ValueError()
            result["advice"] = response["explanation"][:400]
        return result
