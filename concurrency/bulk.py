import csv
from concurrent.futures import ThreadPoolExecutor, as_completed

def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        required = {"media_id", "rating", "comment"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError("CSV columns must be media_id,rating,comment")
        return [{"media_id": int(r["media_id"]), "rating": float(r["rating"]),
                 "comment": r["comment"]} for r in reader]

def submit_bulk(user_id, items, service, workers=5):
    results = []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(service.submit, user_id, x["media_id"],
                               x["rating"], x["comment"]): x for x in items}
        for future in as_completed(futures):
            item = futures[future]
            try:
                results.append({"media_id": item["media_id"],
                                "status": "success", "review_id": future.result()})
            except Exception as exc:
                results.append({"media_id": item["media_id"],
                                "status": "error", "error": str(exc)})
    return results
