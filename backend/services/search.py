def combine_results(keyword_rows, meaning_rows, limit=20):
    results = []
    seen = set()

    # exact word matches go first because they have highlights
    for row in keyword_rows:
        results.append({"brand_name": row[0], "section_name": row[1], "snippet": row[2]})
        seen.add(row[0])

    # then add drugs that only the meaning search found
    for row in meaning_rows:
        if row[0] not in seen:
            results.append({"brand_name": row[0], "section_name": row[1], "snippet": row[2][:300]})
            seen.add(row[0])

    return results[:limit]
