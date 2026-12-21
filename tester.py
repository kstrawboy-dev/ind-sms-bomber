import time, requests
from apis import APIS, _dummy_body

TARGET = "+919876543210"

print(f"Testing {len(APIS)} APIs against {TARGET}\n")
alive, dead = [], []

for api in APIS:
    try:
        url, method, kwargs = api["build"](TARGET, _dummy_body())
        if url is None:
            print(f"  [SKIP] {api['name']:12s} (no key)")
            dead.append(api["name"]); continue

        if method == "GET":
            r = requests.get(url, **kwargs, timeout=10)
        else:
            r = requests.request(method, url, **kwargs, timeout=10)

        ok = api["expect"](r)
        tag = "LIVE" if ok else "DEAD"
        print(f"  [{tag}] {api['name']:12s} http={r.status_code} body={r.text[:60]!r}")
        (alive if ok else dead).append(api["name"])
    except Exception as e:
        print(f"  [DEAD] {api['name']:12s} {type(e).__name__}: {e}")
        dead.append(api["name"])

print(f"\nAlive: {len(alive)} -> {alive}")
print(f"Dead:  {len(dead)} -> {dead}")

# write only the live ones to live_apis.txt so bomber.py can use them
with open("live_apis.txt", "w") as f:
    f.write("\n".join(alive))
print("\nSaved live list -> live_apis.txt")
